"""Write the Lorlin CK1050 footprint and symbol into the BTL_Interface project libraries.

Source: Lorlin CK / CKS rotary switch specification sheet (CKS "same form, fit & function to
the CK range"), page 1 "PRINTED CIRCUIT BOARD HOLE LAYOUT VIEWED FROM FRONT OF PCB":
  - 12 way terminals, hole dia 1.50, on a 22.20 pitch circle, 30 deg apart; way 1 is
    15 deg to the LEFT of bottom-centre, numbering clockwise as viewed.
  - Commons A-D on a 7.70 pitch circle at 45 deg: A lower-left, B upper-left, C upper-right,
    D lower-right. A 2-pole 6-way switch (CK1050) fits A and C only (wafer diagram, page 2).
  - Body 26.20 dia (27.50 over the lugs). Mounting face 18.10 above the PCB.
"Front of PCB" = component side, so these coordinates are used as-is for an F.Cu footprint
(KiCad Y axis points down).

Usage: python3 tools/ck1050.py   (run from the project folder)
"""
import math, re, uuid
from pathlib import Path

PRJ = Path(__file__).resolve().parent.parent
NAME = 'Lorlin_CK_2P6W_PCB'
u = lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL, f'kicad:BTL_Interface:{NAME}:{s}'))

R_WAY, R_COM = 22.20 / 2, 7.70 / 2
DRILL, PAD = 1.50, 2.60


def way_xy(n):
    a = math.radians(15 + 30 * (n - 1))   # measured from bottom-centre, clockwise as viewed
    return round(-R_WAY * math.sin(a), 4), round(R_WAY * math.cos(a), 4)


c45 = round(R_COM * math.sin(math.radians(45)), 4)
COM = {'A': (-c45, c45), 'B': (-c45, -c45), 'C': (c45, -c45), 'D': (c45, c45)}

lines = [f'(footprint "{NAME}"', '\t(version 20260206)', '\t(generator "pcbnew")', '\t(generator_version "10.0")',
         '\t(layer "F.Cu")',
         '\t(descr "Lorlin CK series rotary switch, 2 pole 6 way, PCB terminals (CK1050). Hole layout per Lorlin '
         'CK/CKS specification sheet: 12 ways dia 1.50 on 22.20 PCD at 30 deg (way 1 15 deg left of bottom, '
         'clockwise), commons on 7.70 PCD. Only A (ways 1-6) and C (ways 7-12) fitted on 2-pole; B and D are '
         'unplated clearance holes. Switch body on the component side, spindle perpendicular to the board; '
         'mounting face 18.10 above the PCB.")',
         '\t(tags "rotary switch Lorlin CK CK1050 2P6T")',
         f'\t(property "Reference" "REF**" (at 0 -15.6 0) (layer "F.SilkS") (uuid "{u("ref")}") (effects (font (size 1 1) (thickness 0.15))))',
         f'\t(property "Value" "{NAME}" (at 0 15.6 0) (layer "F.Fab") (uuid "{u("val")}") (effects (font (size 1 1) (thickness 0.15))))',
         f'\t(property "Datasheet" "https://www.farnell.com/datasheets/1754082.pdf" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid "{u("ds")}") (effects (font (size 1.27 1.27) (thickness 0.15))))',
         f'\t(property "Description" "" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid "{u("desc")}") (effects (font (size 1.27 1.27) (thickness 0.15))))',
         '\t(attr through_hole)', '\t(duplicate_pad_numbers_are_jumpers no)']


def circle(r, layer, w, key):
    return (f'\t(fp_circle (center 0 0) (end {r} 0) (stroke (width {w}) (type solid)) (fill no) '
            f'(layer "{layer}") (uuid "{u(key)}"))')


def text(s, x, y, layer, size, key):
    return (f'\t(fp_text user "{s}" (at {x} {y} 0) (layer "{layer}") (uuid "{u(key)}") '
            f'(effects (font (size {size} {size}) (thickness {round(size * 0.15, 3)}))))')


lines += [circle(13.1, 'F.Fab', 0.1, 'fab_body'), circle(13.75, 'F.Fab', 0.1, 'fab_lugs'),
          circle(13.87, 'F.SilkS', 0.12, 'silk'), circle(14.3, 'F.CrtYd', 0.05, 'crt'),
          text('${REFERENCE}', 0, 0, 'F.Fab', 1.0, 'fabref')]
# pin-1 marker on silk, just outside the body at way 1
x1, y1 = way_xy(1)
k = 15.0 / R_WAY
lines.append(f'\t(fp_circle (center {round(x1 * k, 3)} {round(y1 * k, 3)}) (end {round(x1 * k + 0.4, 3)} {round(y1 * k, 3)}) '
             f'(stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS") (uuid "{u("p1")}"))')
for n in range(1, 13):
    x, y = way_xy(n)
    kk = 9.0 / R_WAY
    lines.append(text(str(n), round(x * kk, 3), round(y * kk, 3), 'F.Fab', 0.8, f'lbl{n}'))
for c in 'AC':
    x, y = COM[c]
    lines.append(text(c, round(x * 0.45, 3), round(y * 0.45, 3), 'F.Fab', 0.8, f'lbl{c}'))
for n in range(1, 13):
    x, y = way_xy(n)
    lines.append(f'\t(pad "{n}" thru_hole circle (at {x} {y}) (size {PAD} {PAD}) (drill {DRILL}) '
                 f'(layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "{u("pad" + str(n))}"))')
for c in 'AC':
    x, y = COM[c]
    lines.append(f'\t(pad "{c}" thru_hole circle (at {x} {y}) (size {PAD} {PAD}) (drill {DRILL}) '
                 f'(layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "{u("pad" + c)}"))')
for c in 'BD':
    x, y = COM[c]
    lines.append(f'\t(pad "" np_thru_hole circle (at {x} {y}) (size {DRILL} {DRILL}) (drill {DRILL}) '
                 f'(layers "*.Cu" "*.Mask") (uuid "{u("pad" + c)}"))')
lines += ['\t(embedded_fonts no)', ')']
(PRJ / 'BTL_Interface.pretty' / f'{NAME}.kicad_mod').write_text('\n'.join(lines) + '\n')

# ---------------------------------------------------------------- symbol
# Start from KiCad's Switch:SW_Rotary_2x6 graphics and renumber the pins to Lorlin terminals.
# Original pins 1..6 (top group, top to bottom) -> ways 6..1 ; 7..12 -> ways 12..7 ; 13 -> A ; 14 -> C.
# Position 1 (fully anticlockwise) therefore selects the bottom pin of each group.
lib = Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/Switch.kicad_sym').read_text()
i = lib.index('\n\t(symbol "SW_Rotary_2x6"')
j = lib.index('\n\t)\n', i)
body = lib[i + 1:j + 3]
mp = {str(k): str(7 - k) for k in range(1, 7)}
mp.update({str(k): str(19 - k) for k in range(7, 13)})
mp.update({'13': 'A', '14': 'C'})


def renum(m):
    return f'(name "{mp[m[1]]}"{m[2]}(number "{mp[m[3]]}"'


body = re.sub(r'\(name "(\d+)"(.*?)\(number "(\d+)"', renum, body, flags=re.S)
body = body.replace('"SW_Rotary_2x6', '"Lorlin_CK1050')
body = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "Lorlin_CK1050"', body)
body = re.sub(r'\(property "Footprint" "[^"]*"', '(property "Footprint" "BTL_Interface:Lorlin_CK_2P6W_PCB"', body)
body = re.sub(r'\(property "Datasheet" "[^"]*"', '(property "Datasheet" "https://www.farnell.com/datasheets/1754082.pdf"', body)
body = re.sub(r'\(property "Description" "[^"]*"',
              '(property "Description" "Lorlin CK1050 rotary switch, 2 pole 6 way, non-shorting, PCB. '
              'Pins = Lorlin terminals: ways 1-6 with common A, ways 7-12 with common C. Way 1 / 7 = position 1 (fully anticlockwise)."',
              body)
sym = PRJ / 'BTL_Interface.kicad_sym'
t = sym.read_text()
if '(symbol "Lorlin_CK1050"' in t:
    a = t.index('\n\t(symbol "Lorlin_CK1050"')
    b = t.index('\n\t)\n', a)
    t = t[:a] + t[b + 3:]
k = t.rstrip().rfind(')')
t = t[:k].rstrip('\n') + '\n' + body.rstrip('\n') + '\n)\n'
sym.write_text(t)
print('footprint + symbol written')
