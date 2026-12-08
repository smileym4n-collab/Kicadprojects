"""Split the 3-board TPA3250PFFB.kicad_pcb into one board file per PCB, for fabrication.

The combined file stays the master: lay out and edit there, then re-run this script.
Each output board is a text copy of the master keeping only the top-level items that lie on
that board's Edge.Cuts rectangle:
  - footprints by their position (so a connector overhanging the edge stays with its board);
  - tracks, arcs, vias, zones (incl. fill), drawings and text only if every coordinate is on
    the board (0.5 mm tolerance); anything spanning two boards or none is reported and dropped
    (the 0.2 mm F.Cu frame drawn round all three boards is the one expected case);
  - groups kept where their members are.
pcbnew's Python Remove() corrupts its SWIG objects in KiCad 10, hence the text filter.

POWER is then cut to 2 copper layers in a separate pcbnew process (it has no inner-layer
copper; the script stops if it ever does). The place/drill aux origin of each board is set to its
lower-left corner, for placement files.

Output: fab/<BOARD>/<BOARD>.kicad_pcb + .kicad_pro (rules/net classes from the project)
        + fp-lib-table pointing back at the project libraries.

Usage (system python3 is enough; KiCad's bundled python is called for the layer change):
    python3 tools/split_boards.py
"""
import collections
import re
import shutil
import subprocess
from pathlib import Path

PRJ = Path(__file__).resolve().parent.parent
SRC = PRJ / 'TPA3250PFFB.kicad_pcb'
OUT = PRJ / 'fab'
KPY = '/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3'
TWO_LAYER = {'POWER'}
TOL = 0.5


def children(text, start):
    """Spans (a, b) of the direct children of the s-expression opening at text[start]."""
    out, depth, i, n, a = [], 0, start, len(text), None
    while i < n:
        c = text[i]
        if c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == '\\' else 1
        elif c == '(':
            depth += 1
            if depth == 2:
                a = i
        elif c == ')':
            if depth == 2:
                out.append((a, i + 1))
            depth -= 1
            if depth == 0:
                return out, i
        i += 1
    raise ValueError('unbalanced')


def kind(s):
    return re.match(r'\((\w+)', s)[1]


NUM = r'(-?[\d.]+)'
PTS = re.compile(r'\((?:xy|start|end|mid|at|center) ' + NUM + ' ' + NUM)

t = SRC.read_text()
kids, close = children(t, t.index('(kicad_pcb'))
items = [(a, b, t[a:b]) for a, b in kids]

# board rectangles on Edge.Cuts
rects = []
for a, b, s in items:
    if kind(s) == 'gr_rect' and '(layer "Edge.Cuts")' in s:
        (x1, y1), (x2, y2) = [tuple(map(float, m)) for m in
                              re.findall(r'\((?:start|end) ' + NUM + ' ' + NUM, s)]
        rects.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
assert len(rects) == 3, rects


def board_of_pt(x, y, tol=0.0):
    hits = [i for i, (l, tp, r, bt) in enumerate(rects)
            if l - tol <= x <= r + tol and tp - tol <= y <= bt + tol]
    return hits[0] if len(hits) == 1 else None


def uuid_of(s):
    sub, _ = children(s, 0)
    for a, b in sub:
        if s[a:b].startswith('(uuid '):
            return re.search(r'"([^"]+)"', s[a:b])[1]
    return None


owner, votes, dropped = {}, collections.defaultdict(collections.Counter), []
for idx, (a, b, s) in enumerate(items):
    k = kind(s)
    if k == 'footprint':
        sub, _ = children(s, 0)
        at = next(s[x:y] for x, y in sub if s[x:y].startswith('(at '))
        x, y = map(float, re.match(r'\(at ' + NUM + ' ' + NUM, at).groups())
        bi = board_of_pt(x, y)
        sh = re.search(r'\(sheetname "/([^/"]*)', s)
        if bi is not None and sh:
            votes[bi][sh[1]] += 1
    elif k in ('segment', 'arc', 'via', 'zone', 'gr_rect', 'gr_text', 'gr_line', 'gr_circle',
               'gr_arc', 'gr_poly', 'gr_text_box', 'dimension', 'image', 'table'):
        pts = [tuple(map(float, m)) for m in PTS.findall(s)]
        bs = {board_of_pt(x, y, TOL) for x, y in pts}
        bi = bs.pop() if len(bs) == 1 else None
    else:
        continue  # header blocks and groups: handled below
    owner[idx] = bi
    if bi is None:
        lay = re.findall(r'\(layer "([^"]+)"', s)[:1]
        dropped.append(f'{k} {uuid_of(s)} {" ".join(lay)}')
NAMES = [votes[i].most_common(1)[0][0] for i in range(3)]
assert sorted(NAMES) == ['AMP', 'CONTROL', 'POWER'], NAMES
for d in dropped:
    print('on no single board, dropped:', d)

uuid_board = {uuid_of(items[i][2]): bi for i, bi in owner.items()}
for bi, name in enumerate(NAMES):
    keep = []
    for idx, (a, b, s) in enumerate(items):
        if idx in owner:
            if owner[idx] == bi:
                keep.append(s)
        elif kind(s) == 'group':
            mem = re.search(r'\(members ([^)]*)\)', s)
            ids = re.findall(r'"([^"]+)"', mem[1])
            mine = [u for u in ids if uuid_board.get(u) == bi]
            if mine:
                keep.append(s.replace(mem[0], '(members ' + ' '.join(f'"{u}"' for u in mine) + ')'))
        else:
            keep.append(s)
    l, tp, r, bt = rects[bi]
    body = '\n\t'.join(keep)
    body = re.sub(r'\(aux_axis_origin [-\d.]+ [-\d.]+\)', f'(aux_axis_origin {l} {bt})', body)
    if '(aux_axis_origin' not in body:
        body = body.replace('(setup\n', f'(setup\n\t\t(aux_axis_origin {l} {bt})\n', 1)
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    pcb = d / f'{name}.kicad_pcb'
    pcb.write_text(t[:kids[0][0]] + body + t[kids[-1][1]:])
    shutil.copy(PRJ / 'TPA3250PFFB.kicad_pro', d / f'{name}.kicad_pro')
    if (PRJ / 'fp-lib-table').exists():
        (d / 'fp-lib-table').write_text((PRJ / 'fp-lib-table').read_text()
                                        .replace('${KIPRJMOD}', '${KIPRJMOD}/../..'))
    if name in TWO_LAYER:
        inner = [s for s in keep if kind(s) in ('segment', 'arc', 'zone')
                 and re.search(r'"In\d\.Cu"', s)]
        assert not inner, f'{name}: {len(inner)} inner-layer items, cannot make it 2-layer'
        subprocess.run([KPY, '-c', 'import pcbnew,sys; b=pcbnew.LoadBoard(sys.argv[1]); '
                        'b.SetCopperLayerCount(2); pcbnew.SaveBoard(sys.argv[1], b)', str(pcb)],
                       check=True, capture_output=True)
        # SetCopperLayerCount leaves the old inner copper in the stackup renamed as "dielectric"
        # layers of type copper: replace everything between F.Cu and B.Cu with one 1.51 mm core
        # (2 x 35 um copper + 2 x 10 um mask + 1.51 = 1.6 mm, JLCPCB's standard 2-layer board).
        p = pcb.read_text()
        a = p.index('\t\t\t(layer "dielectric 1"')
        e = p.index('\t\t\t(layer "B.Cu"')
        core = ('\t\t\t(layer "dielectric 1"\n\t\t\t\t(type "core")\n\t\t\t\t(thickness 1.51)\n'
                '\t\t\t\t(material "FR4")\n\t\t\t\t(epsilon_r 4.5)\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n')
        pcb.write_text(p[:a] + core + p[e:])
    n =collections.Counter(kind(s) for s in keep)
    print(f'{name}: {n["footprint"]} footprints, {n["segment"] + n["arc"]} tracks, {n["via"]} vias, '
          f'{n["zone"]} zones, {r - l:.2f} x {bt - tp:.2f} mm -> {pcb.relative_to(PRJ)}')
