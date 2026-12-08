"""Minimal KiCad 10 schematic writer: embeds library symbols, places parts by
pin, draws wires, adds junctions automatically."""
import json, math, re, uuid
from pathlib import Path

LIB = Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols')
q = lambda s: json.dumps(s, ensure_ascii=False)
uid = lambda: str(uuid.uuid4())
G = 1.27
snap = lambda v: round(round(v / G) * G, 4)


PROJECT_LIBS = {'BTL_Interface': Path('/Users/tomwatson/Kicadprojects/BTL_Interface/BTL_Interface.kicad_sym')}


def _raw(lib, name):
    t = (PROJECT_LIBS.get(lib) or LIB / f'{lib}.kicad_sym').read_text()
    i = t.index(f'\n\t(symbol "{name}"')
    j = t.index('\n\t)\n', i)
    return t[i + 1:j + 3]


def _block(text, start):
    """Return the balanced s-expression starting at text[start] == '('."""
    d = 0
    for k in range(start, len(text)):
        c = text[k]
        if c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                return text[start:k + 1]
    raise ValueError


def _children(body):
    """Top-level child s-expressions of a symbol block."""
    out = []
    k = body.index('(') + 1
    while True:
        k = body.find('(', k)
        if k < 0:
            break
        b = _block(body, k)
        out.append(b)
        k += len(b)
    return out


class Sheet:
    def __init__(self, project, title, paper='A3', date='', rev=''):
        self.project, self.title, self.paper = project, title, paper
        self.date, self.rev = date, rev
        self.root = str(uuid.uuid5(uuid.NAMESPACE_URL, f'kicad:{project}:root'))
        self.libs = {}
        self.pins = {}      # lib_id -> {unit: {num: (x, y, type)}}
        self.items = []
        self.wires = []
        self.pinpts = []
        self.labels = []
        self.pwr_n = 0
        self.flg_n = 0

    # ---------- library ----------
    def lib(self, lib_id):
        if lib_id in self.libs:
            return
        lib, name = lib_id.split(':')
        body = _raw(lib, name)
        m = re.search(r'\(extends "(.*?)"\)', body)
        if m:
            parent = m[1]
            pb = _raw(lib, parent)
            kids_p = _children(pb)
            kids_c = _children(body)
            props_c = [k for k in kids_c if k.startswith('(property')]
            have = {re.match(r'\(property "([^"]+)"', k)[1] for k in props_c}
            extra = [k for k in kids_p if k.startswith('(property') and re.match(r'\(property "([^"]+)"', k)[1] not in have]
            # keep KiCad's field order: Reference..Description, then ki_locked etc.
            props_c = props_c[:5] + extra + props_c[5:]
            flags = [k for k in kids_p if not k.startswith('(property') and not k.startswith('(symbol') and not k.startswith('(embedded')]
            subs = [k.replace(f'(symbol "{parent}_', f'(symbol "{name}_') for k in kids_p if k.startswith('(symbol')]
            body = f'(symbol "{name}"\n' + '\n'.join(flags + props_c + subs) + '\n(embedded_fonts no))'
        body = body.replace(f'(symbol "{name}"', f'(symbol {q(lib_id)}', 1)
        self.libs[lib_id] = body
        pins = {}
        for sm in re.finditer(r'\(symbol "' + re.escape(name) + r'_(\d+)_(\d+)"', body):
            sub = _block(body, sm.start())
            u = int(sm[1])
            for pm in re.finditer(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) [-\d.]+\).*?\(number "(\w+)"', sub, re.S):
                pins.setdefault(u, {})[pm[4]] = (float(pm[2]), float(pm[3]), pm[1])
        self.pins[lib_id] = pins

    # ---------- placement ----------
    @staticmethod
    def _xf(px, py, rot, mirror):
        r = math.radians(rot)
        x = px * math.cos(r) - py * math.sin(r)
        y = px * math.sin(r) + py * math.cos(r)
        if mirror == 'x':
            y = -y
        elif mirror == 'y':
            x = -x
        return round(x, 4), round(y, 4)

    def place(self, lib_id, ref, value, x, y, rot=0, unit=1, fp='', mirror=None,
              ref_at=None, val_at=None, hide_val=False, hide_ref=False, fields=None,
              dnp=False, in_bom=True, ref_rot=None, datasheet=''):
        self.lib(lib_id)
        x, y = snap(x), snap(y)
        pinmap = {}
        for u, pp in self.pins[lib_id].items():
            if u in (0, unit):
                for n, (px, py, t) in pp.items():
                    dx, dy = self._xf(px, py, rot, mirror)
                    pinmap[n] = (snap(x + dx), snap(y - dy))
                    self.pinpts.append(pinmap[n])
        ra = ref_at or (x + 3.0, y - 2.0)
        va = val_at or (ra[0], ra[1] + 2.2)
        pr = (rot % 180) if ref_rot is None else ref_rot
        props = [('Reference', ref, ra, hide_ref), ('Value', value, va, hide_val),
                 ('Footprint', fp, (x, y), True), ('Datasheet', datasheet, (x, y), True)]
        for k, v in (fields or {}).items():
            props.append((k, v, (x, y), True))
        ptxt = ''
        for k, v, (px, py), hid in props:
            just = '' if k not in ('Reference', 'Value') else ' (justify left)'
            ptxt += (f'\n\t\t(property {q(k)} {q(v)} (at {px:.2f} {py:.2f} {pr}) '
                     f'(effects (font (size 1.27 1.27)){just}{" (hide yes)" if hid else ""}))')
        mir = f' (mirror {mirror})' if mirror else ''
        self.items.append(
            f'\t(symbol (lib_id {q(lib_id)}) (at {x:.2f} {y:.2f} {rot}){mir} (unit {unit})'
            f' (exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board yes) (dnp {"yes" if dnp else "no"})'
            f' (uuid {q(str(uuid.uuid5(uuid.NAMESPACE_URL, f"kicad:{self.project}:{ref}:{unit}")))}){ptxt}'
            f'\n\t\t(instances (project {q(self.project)} (path "/{self.root}" (reference {q(ref)}) (unit {unit}))))\n\t)')
        return pinmap

    def power(self, name, x, y, rot=0):
        self.pwr_n += 1
        lib_id = f'power:{name}'
        self.place(lib_id, f'#PWR{self.pwr_n:03d}', name, x, y, rot,
                   ref_at=(x, y), hide_ref=True,
                   val_at=(x - 1.5, y + (3.2 if (name == 'GND') ^ (rot == 180) else -3.2)))

    def flag(self, x, y):
        self.flg_n += 1
        self.place('power:PWR_FLAG', f'#FLG{self.flg_n:02d}', 'PWR_FLAG', x, y, 0,
                   ref_at=(x, y), hide_ref=True, val_at=(x - 3, y - 4))

    # ---------- wiring ----------
    def wire(self, *pts):
        pts = [(snap(a), snap(b)) for a, b in pts]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.wires.append((a, b))

    def label(self, name, x, y, rot=0, just='left'):
        x, y = snap(x), snap(y)
        self.labels.append((x, y))
        j = {'left': 'left bottom', 'right': 'right bottom'}[just]
        self.items.append(f'\t(label {q(name)} (at {x:.2f} {y:.2f} {rot}) '
                          f'(effects (font (size 1.27 1.27)) (justify {j})) (uuid {q(uid())}))')

    def text(self, s, x, y, size=1.27, bold=False):
        b = ' (bold yes)' if bold else ''
        self.items.append(f'\t(text {q(s)} (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) '
                          f'(effects (font (size {size} {size}){b}) (justify left top)) (uuid {q(uid())}))')

    def noconn(self, x, y):
        self.items.append(f'\t(no_connect (at {x:.2f} {y:.2f}) (uuid {q(uid())}))')

    def _junctions(self):
        ends = {}
        for a, b in self.wires:
            for p in (a, b):
                ends[p] = ends.get(p, 0) + 1
        for p in self.pinpts:
            if p in ends:
                ends[p] += 1
        pts = set()
        for p, n in ends.items():
            if n >= 3:
                pts.add(p)
        # endpoint lying on the interior of another wire
        for p in ends:
            for a, b in self.wires:
                if p in (a, b):
                    continue
                if a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1]):
                    pts.add(p)
                if a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]):
                    pts.add(p)
        return sorted(pts)

    def write(self, path):
        out = ['(kicad_sch', '\t(version 20260306)', '\t(generator "eeschema")',
               '\t(generator_version "10.0")', f'\t(uuid {q(self.root)})', f'\t(paper {q(self.paper)})',
               f'\t(title_block (title {q(self.title)}) (date {q(self.date)}) (rev {q(self.rev)}))',
               '\t(lib_symbols']
        out += ['\t\t' + v.replace('\n', '\n\t\t') for v in self.libs.values()]
        out.append('\t)')
        for p in self._junctions():
            out.append(f'\t(junction (at {p[0]:.2f} {p[1]:.2f}) (diameter 0) (color 0 0 0 0) (uuid {q(uid())}))')
        for a, b in self.wires:
            out.append(f'\t(wire (pts (xy {a[0]:.2f} {a[1]:.2f}) (xy {b[0]:.2f} {b[1]:.2f})) '
                       f'(stroke (width 0) (type default)) (uuid {q(uid())}))')
        out += self.items
        out += ['\t(sheet_instances (path "/" (page "1")))', '\t(embedded_fonts no)', ')']
        Path(path).write_text('\n'.join(out) + '\n')
