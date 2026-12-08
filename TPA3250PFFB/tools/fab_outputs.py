"""Gerbers, drill files and a BOM for each board split out by tools/split_boards.py.

Settings follow JLCPCB's KiCad guidance: Protel extensions, no X2/netlist attributes,
soldermask subtracted from silkscreen, Excellon in mm with separate PTH/NPTH files.
Each board gets fab/<BOARD>/gerbers/ and a zip of it to upload, plus <BOARD>-BOM.csv
(grouped by value / footprint / part number, from the fields on the board's footprints).

Run after split_boards.py and after refilling zones / DRC on the split boards:
    python3 tools/fab_outputs.py
"""
import collections
import csv
import re
import shutil
import subprocess
from pathlib import Path

PRJ = Path(__file__).resolve().parent.parent
FAB = PRJ / 'fab'
CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
COMMON = 'F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'


def fields(fp):
    get = lambda k: (re.search(r'\(property "' + re.escape(k) + r'" "((?:[^"\\]|\\.)*)"', fp) or [0, ''])[1]
    lib_id = re.match(r'\s*\(footprint "([^"]+)"', fp)[1]  # board files keep the footprint name in the header
    return {'ref': get('Reference'), 'value': get('Value'), 'footprint': lib_id.split(':')[-1],
            'mfr': get('Manufacturer_Name'), 'mpn': get('Manufacturer_Part_Number'),
            'dnp': '(dnp yes)' in fp or re.search(r'\(attr [^)]*\bdnp\b', fp) is not None,
            'excluded': re.search(r'\(attr [^)]*exclude_from_bom', fp) is not None}


def refkey(r):
    m = re.match(r'([A-Za-z#]+)(\d*)', r)
    return m[1], int(m[2] or 0)


for name in ('POWER', 'AMP', 'CONTROL'):
    d = FAB / name
    pcb = d / f'{name}.kicad_pcb'
    text = pcb.read_text()
    cu = re.findall(r'\(\d+ "((?:F|B|In\d+)\.Cu)" signal\)', text)
    g = d / 'gerbers'
    shutil.rmtree(g, ignore_errors=True)
    g.mkdir()
    subprocess.run([CLI, 'pcb', 'export', 'gerbers', '-o', str(g), '-l', ','.join(cu + [COMMON]),
                    '--no-x2', '--no-netlist', '--subtract-soldermask', pcb.name],
                   cwd=d, check=True, capture_output=True)
    subprocess.run([CLI, 'pcb', 'export', 'drill', '-o', str(g) + '/', '--format', 'excellon',
                    '--excellon-units', 'mm', '--excellon-zeros-format', 'decimal',
                    '--excellon-oval-format', 'alternate', '--excellon-separate-th',
                    '--generate-map', '--map-format', 'gerberx2', pcb.name],
                   cwd=d, check=True, capture_output=True)
    z = shutil.make_archive(str(d / f'{name}-gerbers'), 'zip', g)

    fps = re.findall(r'\n\t\(footprint .*?\n\t\)', text, flags=re.S)
    rows = collections.OrderedDict()
    for f in sorted((fields(x) for x in fps), key=lambda f: refkey(f['ref'])):
        if f['excluded'] or not f['mpn']:
            continue
        k = (f['value'], f['footprint'], f['mfr'], f['mpn'], f['dnp'])
        rows.setdefault(k, []).append(f['ref'])
    with open(d / f'{name}-BOM.csv', 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['Qty', 'References', 'Value', 'Footprint', 'Manufacturer', 'MPN', 'DNP'])
        for (val, fpn, mfr, mpn, dnp), refs in rows.items():
            w.writerow([len(refs), ' '.join(refs), val, fpn, mfr, mpn, 'DNP' if dnp else ''])
    skipped = sorted({fields(x)['ref'] for x in fps} - {r for v in rows.values() for r in v}, key=refkey)
    files = sorted(p.name for p in g.iterdir())
    print(f'{name}: {len(cu)} copper layers, {len(files)} files -> {Path(z).relative_to(PRJ)}; '
          f'BOM {sum(map(len, rows.values()))} parts on {len(rows)} lines; no part number: {" ".join(skipped)}')
