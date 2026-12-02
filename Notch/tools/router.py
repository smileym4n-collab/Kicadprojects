"""Small 2-layer grid router for the Notch board.

Reads the pad dump from build_pcb.py, routes every net except GND with A* on a
0.127 mm grid (top layer preferred, bottom layer and vias penalised so the
bottom GND plane stays as whole as possible), then gives every SMD GND pad a
short stub and a via to the bottom plane.  Writes tracks/vias as JSON for
apply_routes.py.

  python3 tools/router.py pads.json routes.json [preview.png]
"""
import heapq
import json
import math
import sys

import numpy as np

PADS, OUT = sys.argv[1], sys.argv[2]
PREVIEW = sys.argv[3] if len(sys.argv) > 3 else None

G = 0.127            # grid pitch (mm)
CLR = 0.22           # copper clearance used by the router (DRC rule is 0.2)
EDGE = 0.5           # copper to board edge
W_SIG, W_PWR, W_GND = 0.25, 0.5, 0.4
VIA_D, VIA_DRILL = 0.6, 0.3
COST_B = 4.0         # bottom-layer step multiplier
COST_VIA = 20.0      # in grid steps
POWER = {'+15V', '-15V'}

d = json.load(open(PADS))
W, H = d['W'], d['H']
NX, NY = int(round(W / G)) + 1, int(round(H / G)) + 1
xs = np.arange(NX) * G
ys = np.arange(NY) * G
LAYERS = ('F', 'B')

# ------------------------------------------------------------------ geometry


def poly_dist(px, py, poly):
    """Distance from grid points (px, py arrays) to polygon; 0 inside."""
    poly = np.asarray(poly)
    if not np.allclose(poly[0], poly[-1]):
        poly = np.vstack([poly, poly[:1]])
    x1, y1 = poly[:-1, 0], poly[:-1, 1]
    x2, y2 = poly[1:, 0], poly[1:, 1]
    P = np.stack([px.ravel(), py.ravel()], 1)
    best = np.full(P.shape[0], np.inf)
    inside = np.zeros(P.shape[0], bool)
    for a, b, c, e in zip(x1, y1, x2, y2):
        dx, dy = c - a, e - b
        L2 = dx * dx + dy * dy or 1e-12
        t = np.clip(((P[:, 0] - a) * dx + (P[:, 1] - b) * dy) / L2, 0, 1)
        qx, qy = a + t * dx, b + t * dy
        best = np.minimum(best, np.hypot(P[:, 0] - qx, P[:, 1] - qy))
        cond = ((b > P[:, 1]) != (e > P[:, 1]))
        xint = a + (P[:, 1] - b) * dx / (dy if dy else 1e-12)
        inside ^= cond & (P[:, 0] < xint)
    best[inside] = 0
    return best.reshape(px.shape)


def seg_dist(px, py, a, b, c, e):
    dx, dy = c - a, e - b
    L2 = dx * dx + dy * dy or 1e-12
    t = np.clip(((px - a) * dx + (py - b) * dy) / L2, 0, 1)
    return np.hypot(px - (a + t * dx), py - (b + t * dy))


class Obj:
    """A piece of copper: pad polygon, track segment or via disc."""

    def __init__(self, net, layers, kind, geom, r=0.0):
        self.net, self.layers, self.kind, self.geom, self.r = net, layers, kind, geom, r
        if kind == 'poly':
            p = np.asarray(geom)
            self.bb = (p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max())
        elif kind == 'seg':
            a, b, c, e = geom
            self.bb = (min(a, c) - r, min(b, e) - r, max(a, c) + r, max(b, e) + r)
        else:  # disc
            x, y = geom
            self.bb = (x - r, y - r, x + r, y + r)

    def dist(self, px, py):
        if self.kind == 'poly':
            return poly_dist(px, py, self.geom)
        if self.kind == 'seg':
            return seg_dist(px, py, *self.geom) - self.r
        x, y = self.geom
        return np.hypot(px - x, py - y) - self.r


objs = []
pads = d['pads']
for p in pads:
    if not p['poly']:
        continue
    if p['kind'] == 'npth':
        objs.append(Obj('__npth', ('F', 'B'), 'poly', p['poly']))
    else:
        objs.append(Obj(p['net'] or f"__nc_{p['ref']}_{p['num']}", tuple(p['layers']), 'poly', p['poly']))

HOLES = [(p['x'], p['y'], p['drill'] / 2) for p in pads if p['drill'] > 0]
MOUNT = [(p['x'], p['y']) for p in pads if p['kind'] == 'npth']


def hole_block(keepout_mount=False):
    """Cells where a via would break hole-to-hole clearance (0.25 mm) or sit in a mounting-hole keepout."""
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    m = np.zeros((NX, NY), bool)
    for x, y, r in HOLES:
        m |= np.hypot(X - x, Y - y) < r + VIA_DRILL / 2 + 0.3
    if keepout_mount:
        for x, y in MOUNT:
            m |= np.hypot(X - x, Y - y) < 3.2 + VIA_D / 2 + 0.3
    return m


HB = None

# board edge mask (True = too close to edge for a track of width w)


def edge_block(w):
    m = EDGE + w / 2
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    return (X < m) | (Y < m) | (X > W - m) | (Y > H - m)


def blocked(net, w, layer, extra=0.0):
    """Cells whose centre is closer than w/2 + CLR to copper of another net."""
    m = np.zeros((NX, NY), bool)
    lim = w / 2 + CLR + extra
    for o in objs:
        if o.net == net or layer not in o.layers:
            continue
        i0 = max(0, int((o.bb[0] - lim) / G) - 1)
        i1 = min(NX, int((o.bb[2] + lim) / G) + 2)
        j0 = max(0, int((o.bb[1] - lim) / G) - 1)
        j1 = min(NY, int((o.bb[3] + lim) / G) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1], indexing='ij')
        m[i0:i1, j0:j1] |= o.dist(X, Y) < lim
    return m | edge_block(w)


def cells_in(poly, shrink=0.0):
    p = np.asarray(poly)
    i0, i1 = max(0, int(p[:, 0].min() / G)), min(NX, int(p[:, 0].max() / G) + 2)
    j0, j1 = max(0, int(p[:, 1].min() / G)), min(NY, int(p[:, 1].max() / G) + 2)
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1], indexing='ij')
    inside = poly_dist(X, Y, poly) == 0
    if shrink:
        # keep only cells at least `shrink` inside the outline
        q = np.asarray(poly)
        if not np.allclose(q[0], q[-1]):
            q = np.vstack([q, q[:1]])
        dd = np.full(X.shape, np.inf)
        for a, b, c, e in zip(q[:-1, 0], q[:-1, 1], q[1:, 0], q[1:, 1]):
            dd = np.minimum(dd, seg_dist(X, Y, a, b, c, e))
        inside &= dd >= shrink
    ii, jj = np.nonzero(inside)
    cells = list(zip((ii + i0).tolist(), (jj + j0).tolist()))
    if not cells:  # tiny pad: nearest cell to centroid
        cx, cy = p[:, 0].mean(), p[:, 1].mean()
        cells = [(int(round(cx / G)), int(round(cy / G)))]
    return cells


# ------------------------------------------------------------------ A*
DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
        (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]


def astar(sources, targets, free, via_ok, layer_cost, max_expand=2_000_000):
    """sources/targets: sets of (l, i, j). free[l]: bool arrays. Returns path list."""
    tl = np.array([[t[1], t[2]] for t in targets], float)

    def h(i, j):
        dd = np.abs(tl - (i, j))
        mn = np.minimum(dd[:, 0], dd[:, 1])
        mx = np.maximum(dd[:, 0], dd[:, 1])
        return float((mx + 0.4142 * mn).min())

    tset = set(targets)
    openh = []
    g = {}
    parent = {}
    for s in sources:
        g[s] = 0.0
        heapq.heappush(openh, (h(s[1], s[2]), 0.0, s))
        parent[s] = None
    n = 0
    while openh:
        f, gc, s = heapq.heappop(openh)
        if gc > g.get(s, math.inf):
            continue
        if s in tset:
            path = []
            while s is not None:
                path.append(s)
                s = parent[s]
            return path[::-1]
        n += 1
        if n > max_expand:
            return None
        l, i, j = s
        lc = layer_cost[l]
        for di, dj, c in DIRS:
            ni, nj = i + di, j + dj
            if not (0 <= ni < NX and 0 <= nj < NY):
                continue
            if not free[l][ni, nj]:
                continue
            if di and dj and not (free[l][i + di, j] and free[l][i, j + dj]):
                continue  # no corner cutting
            ns = (l, ni, nj)
            ng = gc + c * lc
            if ng < g.get(ns, math.inf):
                g[ns] = ng
                parent[ns] = s
                heapq.heappush(openh, (ng + h(ni, nj), ng, ns))
        if via_ok[i, j]:
            ns = (1 - l, i, j)
            if free[1 - l][i, j]:
                ng = gc + COST_VIA
                if ng < g.get(ns, math.inf):
                    g[ns] = ng
                    parent[ns] = s
                    heapq.heappush(openh, (ng + h(i, j), ng, ns))
    return None


# ------------------------------------------------------------------ path -> copper
def simplify(cells):
    """Collapse a run of grid cells (same layer) to corner points."""
    if len(cells) <= 2:
        return cells
    out = [cells[0]]
    for a, b, c in zip(cells, cells[1:], cells[2:]):
        if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
            out.append(b)
    out.append(cells[-1])
    return out


tracks, vias = [], []


def commit(net, w, path):
    runs = []
    cur = [path[0]]
    for s in path[1:]:
        if s[0] != cur[-1][0]:
            runs.append(cur)
            vias.append((s[1] * G, s[2] * G, net))
            objs.append(Obj(net, ('F', 'B'), 'disc', (s[1] * G, s[2] * G), VIA_D / 2))
            cur = [s]
        else:
            cur.append(s)
    runs.append(cur)
    for run in runs:
        lay = LAYERS[run[0][0]]
        pts = simplify([(c[1], c[2]) for c in run])
        for (i0, j0), (i1, j1) in zip(pts, pts[1:]):
            seg = (i0 * G, j0 * G, i1 * G, j1 * G)
            tracks.append(seg + (w, lay, net))
            objs.append(Obj(net, (lay,), 'seg', seg, w / 2))


def pad_cells(p):
    cells = cells_in(p['poly'], shrink=0.05)
    return [(LAYERS.index(l), i, j) for l in p['layers'] for (i, j) in cells]


def route_net(net, w):
    terms = [p for p in pads if p['net'] == net and p['kind'] != 'npth']
    if len(terms) < 2:
        return True
    free = [~blocked(net, w, 'F'), ~blocked(net, w, 'B')]
    vb = ~(blocked(net, VIA_D, 'F', extra=0.0) | blocked(net, VIA_D, 'B') | hole_block(True))
    for p in terms:  # pads of this net stay enterable
        for (l, i, j) in pad_cells(p):
            free[l][i, j] = True
    # start from the terminal nearest the centroid
    cx = np.mean([p['x'] for p in terms]); cy = np.mean([p['y'] for p in terms])
    terms.sort(key=lambda p: (p['x'] - cx) ** 2 + (p['y'] - cy) ** 2)
    tree = set(pad_cells(terms[0]))
    todo = terms[1:]
    layer_cost = (1.0, COST_B)
    ok = True
    while todo:
        targets = set()
        owner = {}
        for k, p in enumerate(todo):
            for c in pad_cells(p):
                targets.add(c)
                owner[c] = k
        path = astar(tree, targets, free, vb, layer_cost)
        if path is None:
            print(f'  FAILED {net}: {len(todo)} terminal(s) left, e.g. {todo[0]["ref"]}.{todo[0]["num"]}')
            ok = False
            break
        commit(net, w, path)
        k = owner[path[-1]]
        tree |= set(path) | set(pad_cells(todo[k]))
        todo.pop(k)
    return ok


def gnd_stubs():
    """Give every top-only GND pad a short stub + via to the bottom GND plane."""
    n_ok = 0
    for p in pads:
        if p['net'] != 'GND' or p['layers'] != ['F']:
            continue
        free = [~blocked('GND', W_GND, 'F'), ~blocked('GND', W_GND, 'B')]
        vb = ~(blocked('GND', VIA_D, 'F') | blocked('GND', VIA_D, 'B') | hole_block(True))
        src = set(pad_cells(p))
        for (l, i, j) in src:
            free[l][i, j] = True
        # targets: any bottom-layer cell within 3 mm where a via is allowed
        ci, cj = int(p['x'] / G), int(p['y'] / G)
        R = int(3.0 / G)
        tg = set()
        for i in range(max(1, ci - R), min(NX - 1, ci + R)):
            for j in range(max(1, cj - R), min(NY - 1, cj + R)):
                if vb[i, j] and free[0][i, j]:
                    tg.add((1, i, j))
        path = astar(src, tg, free, vb, (1.0, 50.0), max_expand=200_000)
        if path is None:
            print(f'  no GND via for {p["ref"]}.{p["num"]}')
            continue
        # path ends on layer B straight after the via: keep the F part + via
        fpart = [s for s in path if s[0] == 0]
        commit('GND', W_GND, fpart + [path[-1]]) if len(fpart) > 1 else None
        if len(fpart) == 1:
            s = path[-1]
            vias.append((s[1] * G, s[2] * G, 'GND'))
            objs.append(Obj('GND', ('F', 'B'), 'disc', (s[1] * G, s[2] * G), VIA_D / 2))
        n_ok += 1
    print(f'  GND stubs: {n_ok}')


# ------------------------------------------------------------------ order
nets = sorted({p['net'] for p in pads if p['net'] and p['net'] != 'GND'})
FIRST = ['/NOTCH', '/RT', '/CT', 'Net-(R9-Pad2)', 'Net-(R10-Pad2)', 'Net-(C5-Pad2)', 'Net-(C6-Pad2)',
         '/DRV', '/DRV_INV', 'Net-(U1A-+)', 'Net-(J1-Tip)', 'Net-(U1B--)', '/NBUF', '/CAL']
order = [n for n in FIRST if n in nets]
order += [n for n in nets if n not in order and n not in POWER]
order += [n for n in nets if n in POWER]
failed = []
for net in order:
    w = W_PWR if net in POWER else W_SIG
    print('routing', net, w)
    if not route_net(net, w):
        failed.append(net)
gnd_stubs()


def stitch(pitch=4.0, margin=1.5):
    """GND vias on a grid wherever both layers are clear (ties top pour to bottom plane)."""
    vb = ~(blocked('GND', VIA_D, 'F', extra=0.45) | blocked('GND', VIA_D, 'B', extra=0.45) | hole_block(True))
    n = 0
    y = margin
    while y < H - margin:
        x = margin
        while x < W - margin:
            i, j = int(round(x / G)), int(round(y / G))
            if vb[i, j]:
                vias.append((i * G, j * G, 'GND'))
                objs.append(Obj('GND', ('F', 'B'), 'disc', (i * G, j * G), VIA_D / 2))
                # keep later vias at least `pitch` apart
                r = int(pitch / G)
                vb[max(0, i - r):i + r, max(0, j - r):j + r] = False
                n += 1
            x += pitch / 2
        y += pitch / 2
    print(f'  stitching vias: {n}')


stitch()
json.dump(dict(tracks=tracks, vias=vias, failed=failed, G=G), open(OUT, 'w'))
print(f'{len(tracks)} track segments, {len(vias)} vias, failed: {failed}')

if PREVIEW:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(W / 4, H / 4), dpi=150)
    for p in pads:
        if p['poly']:
            q = np.asarray(p['poly'])
            ax.fill(q[:, 0], q[:, 1], color='#c83' if p['layers'] == ['F'] else '#bb8', lw=0)
    for x1, y1, x2, y2, w, lay, net in tracks:
        ax.plot([x1, x2], [y1, y2], color='#d22' if lay == 'F' else '#22d', lw=w * 72 / 4 * 0.9 * 4 / 1,
                solid_capstyle='round', alpha=0.8)
    for x, y, net in vias:
        ax.add_patch(plt.Circle((x, y), VIA_D / 2, color='k'))
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(plt.Rectangle((0, 0), W, H, fill=False, lw=0.5))
    fig.savefig(PREVIEW, bbox_inches='tight')
