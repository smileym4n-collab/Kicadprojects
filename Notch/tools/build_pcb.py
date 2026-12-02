"""Place the Notch board from the schematic netlist (2 layers, compact) and dump
pad geometry for tools/router.py.  No tracks, no zones (apply_routes.py adds them).

Run with KiCad's bundled Python:
  KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
  $KPY tools/build_pcb.py net.xml Notch.kicad_pcb pads.json
Re-running wipes the board, including any routing.
"""
import json
import sys
import xml.etree.ElementTree as ET
import pcbnew

NET_XML, OUT, PADS_JSON = sys.argv[1:4]
FPDIR = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
PRJ = '/Users/tomwatson/Kicadprojects/Notch'
X0, Y0 = 100.0, 100.0          # board origin on the page
W, H = 81.0, 40.0              # board size (mm)
MM = pcbnew.FromMM

# ---------------------------------------------------------------- placement
# ref: (x, y, rotation) in board-local mm (origin = top-left corner), KiCad rotation (CCW +)
P = {
    # 01 input buffer and inverter
    'J1': (2.4, 17.0, 270),
    'R2': (11.4, 17.0, 0), 'R1': (11.4, 20.4, 90),
    'U1': (17.5, 17.0, 0), 'C15': (20.3, 12.5, 0), 'C16': (14.7, 21.5, 0),
    'R4': (22.6, 17.0, 90), 'R3': (24.6, 17.0, 90),
    'R11': (16.4, 25.0, 0), 'R12': (21.0, 25.0, 0),
    'TP1': (24.6, 11.0, 0),
    # 02 twin-T: injection parts + R/2 on top, CT row, RT row, C1/C2 below
    'R9': (29.6, 9.6, 90), 'R10': (31.6, 9.6, 90), 'R7': (33.6, 9.6, 90),
    'R8': (35.6, 9.6, 90), 'C5': (37.6, 9.6, 90), 'C6': (39.6, 9.6, 90),
    'C3': (30.6, 14.0, 0), 'C4': (37.6, 14.0, 0),
    'R5': (30.6, 20.5, 0), 'R6': (37.6, 20.5, 0),
    'C1': (33.1, 24.2, 90), 'C2': (35.1, 24.2, 90),
    'RV1': (33.0, 3.0, 0), 'RV2': (43.6, 3.0, 0), 'RV3': (54.2, 3.0, 0), 'RV4': (64.8, 3.0, 0),
    # 03 notch buffer, select, stage 1
    'U2': (46.0, 17.0, 0), 'C17': (48.8, 12.5, 0), 'C18': (43.2, 21.5, 0),
    'TP2': (43.0, 10.5, 0),
    'JP1': (41.0, 27.0, 90),
    'R13': (48.0, 21.6, 90),
    'R14': (50.9, 17.0, 90), 'C8': (52.9, 17.0, 90), 'R15': (50.9, 20.8, 90),
    'JP2': (50.9, 24.4, 0),
    'C7': (44.0, 34.0, 0),
    # 04 stages 2-3 and output
    'C9': (53.0, 34.0, 0),
    'U3': (62.0, 17.0, 0), 'C19': (64.6, 12.5, 0), 'C20': (61.6, 21.5, 0),
    'C10': (55.1, 15.7, 90), 'R17': (57.1, 15.7, 90), 'R18': (57.1, 19.6, 90),
    'R16': (55.1, 19.9, 90),
    'JP3': (57.1, 24.4, 0),
    'C11': (62.0, 34.0, 0), 'R19': (63.9, 24.2, 90),
    'R20': (66.9, 17.0, 90), 'C12': (68.9, 17.0, 90), 'R21': (66.9, 20.8, 90),
    'JP4': (66.9, 24.4, 0),
    'R22': (70.9, 17.0, 90),
    'J2': (W - 2.4, 17.0, 90),
    # 05 power
    'J3': (9.0, 33.5, 0),
    'D1': (20.5, 31.0, 0), 'D2': (20.5, 35.5, 0),
    'C13': (27.0, 31.0, 0), 'C14': (34.4, 34.2, 0),
    'TP3': (5.0, 28.0, 0),
    # mounting holes
    'H1': (3.5, 3.5, 0), 'H2': (W - 3.5, 3.5, 0), 'H3': (3.5, H - 3.5, 0), 'H4': (W - 3.5, H - 3.5, 0),
}


def load_fp(lid):
    lib, name = lid.split(':')
    path = f'{PRJ}/Notch.pretty' if lib == 'Notch' else f'{FPDIR}/{lib}.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f'footprint not found: {lid}')
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


board = pcbnew.CreateEmptyBoard()
board.SetCopperLayerCount(2)
board.GetDesignSettings().SetBoardThickness(MM(1.6))

tree = ET.parse(NET_XML)
nets, pad_net = {}, {}
for n in tree.find('nets'):
    ni = pcbnew.NETINFO_ITEM(board, n.get('name'))
    board.Add(ni)
    nets[n.get('name')] = ni
    for node in n.findall('node'):
        pad_net[(node.get('ref'), node.get('pin'))] = ni

missing = []
for c in tree.find('components'):
    ref = c.get('ref')
    fp = load_fp(c.findtext('footprint'))
    fp.SetReference(ref)
    fp.SetValue(c.findtext('value'))
    ts = [t.text for t in c.iter('tstamps')][0].split()[0]
    fp.SetPath(pcbnew.KIID_PATH('/' + ts))
    fp.SetSheetname('Root')
    fp.SetSheetfile('Notch.kicad_sch')
    for f in c.iter('field'):
        name = f.get('name')
        if name and f.text and name not in ('Footprint', 'Datasheet', 'Description', 'Value', 'Reference'):
            fp.SetField(name, f.text)
            fld = fp.GetField(name)
            if fld is not None:
                fld.SetVisible(False)
    ds_url = c.findtext('datasheet')
    if ds_url and ds_url != '~':
        fp.SetField('Datasheet', ds_url)
    fp.SetExcludedFromBOM(c.find("property[@name='exclude_from_bom']") is not None)
    if ref not in P:
        missing.append(ref)
        x, y, r = W + 10, 0, 0
    else:
        x, y, r = P[ref]
    board.Add(fp)
    fp.SetPosition(pcbnew.VECTOR2I_MM(X0 + x, Y0 + y))
    fp.SetOrientationDegrees(r)
    for pad in fp.Pads():
        ni = pad_net.get((ref, pad.GetNumber()))
        if ni is not None:
            pad.SetNet(ni)
if missing:
    print('NOT PLACED:', missing)

rect = pcbnew.PCB_SHAPE(board)
rect.SetShape(pcbnew.SHAPE_T_RECT)
rect.SetStart(pcbnew.VECTOR2I_MM(X0, Y0))
rect.SetEnd(pcbnew.VECTOR2I_MM(X0 + W, Y0 + H))
rect.SetLayer(pcbnew.Edge_Cuts)
rect.SetWidth(MM(0.1))
board.Add(rect)

pcbnew.SaveBoard(OUT, board)

# ---------------------------------------------------------------- pad dump
pads = []
for fp in board.GetFootprints():
    for pad in fp.Pads():
        layers = []
        if pad.IsOnLayer(pcbnew.F_Cu):
            layers.append('F')
        if pad.IsOnLayer(pcbnew.B_Cu):
            layers.append('B')
        attr = pad.GetAttribute()
        kind = {pcbnew.PAD_ATTRIB_PTH: 'pth', pcbnew.PAD_ATTRIB_SMD: 'smd', pcbnew.PAD_ATTRIB_NPTH: 'npth'}.get(attr, 'other')
        lay = pcbnew.F_Cu if 'F' in layers else pcbnew.B_Cu
        poly = pad.GetEffectivePolygon(lay, pcbnew.ERROR_INSIDE)
        pts = []
        if poly.OutlineCount():
            o = poly.Outline(0)
            pts = [(o.CPoint(i).x / 1e6 - X0, o.CPoint(i).y / 1e6 - Y0) for i in range(o.PointCount())]
        pos = pad.GetPosition()
        drill = pad.GetDrillSize()
        pads.append(dict(ref=fp.GetReference(), num=pad.GetNumber(), net=pad.GetNetname(),
                         x=pos.x / 1e6 - X0, y=pos.y / 1e6 - Y0, layers=layers, kind=kind,
                         drill=max(drill.x, drill.y) / 1e6, poly=pts))
json.dump(dict(W=W, H=H, X0=X0, Y0=Y0, pads=pads), open(PADS_JSON, 'w'))
print('saved', OUT, len(list(board.GetFootprints())), 'footprints;', len(pads), 'pads')
