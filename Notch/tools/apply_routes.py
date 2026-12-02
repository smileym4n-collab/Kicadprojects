"""Apply router.py output to the board: tracks, vias, GND pours on both layers.

  KPY tools/apply_routes.py Notch.kicad_pcb routes.json
"""
import json
import sys
import pcbnew

PCB, ROUTES = sys.argv[1:3]
X0, Y0 = 100.0, 100.0
MM = pcbnew.FromMM
board = pcbnew.LoadBoard(PCB)
r = json.load(open(ROUTES))

for t in list(board.GetTracks()):
    board.Remove(t)
for z in list(board.Zones()):
    board.Remove(z)

nets = board.GetNetsByName()


def net(name):
    return nets[name] if name in nets else nets[pcbnew.wxString(name)]


for x1, y1, x2, y2, w, lay, n in r['tracks']:
    if (x1, y1) == (x2, y2):
        continue
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pcbnew.VECTOR2I_MM(X0 + x1, Y0 + y1))
    t.SetEnd(pcbnew.VECTOR2I_MM(X0 + x2, Y0 + y2))
    t.SetWidth(MM(w))
    t.SetLayer(pcbnew.F_Cu if lay == 'F' else pcbnew.B_Cu)
    t.SetNet(net(n))
    board.Add(t)

for x, y, n in r['vias']:
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pcbnew.VECTOR2I_MM(X0 + x, Y0 + y))
    v.SetWidth(MM(0.6))
    v.SetDrill(MM(0.3))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetNet(net(n))
    board.Add(v)

# board size from the Edge.Cuts rectangle
bb = board.GetBoardEdgesBoundingBox()
pts = [(bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())]
gnd = net('GND')
for layer in (pcbnew.B_Cu, pcbnew.F_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(gnd)
    o = z.Outline()
    o.NewOutline()
    for px, py in pts:
        o.Append(px, py)
    z.SetLocalClearance(MM(0.3))
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)

# J3 GND pin: solid to the pours (the +/-15 V tracks either side leave room for one spoke only)
for fp in board.GetFootprints():
    if fp.GetReference() == 'J3':
        for pad in fp.Pads():
            if pad.GetNetname() == 'GND':
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# ------------------------------------------------------------------ silkscreen
SMALL = ('R_0805', 'C_0805', 'C_0603', 'MountingHole')
edge = board.GetBoardEdgesBoundingBox()
inner = pcbnew.BOX2I(edge.GetPosition(), edge.GetSize())
inner.Inflate(-MM(0.5))
keep = []   # boxes silk text must avoid
for fp in board.GetFootprints():
    for pad in fp.Pads():
        bx = pad.GetBoundingBox()
        bx.Inflate(MM(0.25))
        keep.append(bx)
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() != 'PCB_TEXT':
            bx = g.GetBoundingBox()
            bx.Inflate(MM(0.15))
            keep.append(bx)
for v in board.GetTracks():
    if v.GetClass() == 'PCB_VIA':
        bx = v.GetBoundingBox()
        bx.Inflate(MM(0.15))
        keep.append(bx)


def fits(item):
    bx = item.GetBoundingBox()
    if not inner.Contains(bx):
        return False
    return not any(bx.Intersects(k) for k in keep)


def spiral(x0, y0, rmax=7.0, step=0.25):
    yield (x0, y0)
    r = step
    while r <= rmax:
        n = max(8, int(2 * 3.14159 * r / step))
        for k in range(n):
            a = 2 * 3.14159 * k / n
            yield (x0 + r * pcbnew_cos(a), y0 + r * pcbnew_sin(a))
        r += step


import math
pcbnew_cos, pcbnew_sin = math.cos, math.sin


def place_near(item, x0, y0, prefer=None, rmax=7.0):
    """Put item at the free spot nearest (x0, y0) (absolute mm); prefer = list of exact spots tried first."""
    for (x, y) in (prefer or []):
        item.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        if fits(item):
            break
    else:
        for (x, y) in spiral(x0, y0, rmax):
            item.SetPosition(pcbnew.VECTOR2I_MM(x, y))
            if fits(item):
                break
        else:
            return False
    bx = item.GetBoundingBox()
    bx.Inflate(MM(0.2))
    keep.append(bx)
    return True


unplaced = []
X0, Y0 = 100.0, 100.0
fps = sorted(board.GetFootprints(), key=lambda f: f.GetReference())
for fp in fps:
    ref = fp.Reference()
    lib = fp.GetFPID().GetLibItemName().wx_str()
    if lib.startswith(SMALL) or fp.GetReference().startswith(('RV', 'TP', 'H')):
        ref.SetLayer(pcbnew.F_Fab)
        ref.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5)))
        ref.SetTextThickness(MM(0.08))
        ref.SetPosition(fp.GetPosition())
        ref.SetTextAngleDegrees(fp.GetOrientationDegrees() % 180)
        ref.SetVisible(not lib.startswith('MountingHole'))
        continue
    ref.SetLayer(pcbnew.F_SilkS)
    ref.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
    ref.SetTextThickness(MM(0.12))
    ref.SetTextAngleDegrees(0)
    bx = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox()
    c = bx.GetCenter()
    top = (c.x / 1e6, bx.GetTop() / 1e6 - 0.8)
    if not place_near(ref, c.x / 1e6, c.y / 1e6, prefer=[top]):
        unplaced.append(fp.GetReference())


def label(text, ref, dx, dy, size=0.8):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(text)
    tx.SetLayer(pcbnew.F_SilkS)
    tx.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    tx.SetTextThickness(MM(0.12 if size < 1 else 0.15))
    board.Add(tx)
    if ref:
        p = board.FindFootprintByReference(ref).GetPosition()
        x0, y0 = p.x / 1e6 + dx, p.y / 1e6 + dy
    else:
        x0, y0 = X0 + dx, Y0 + dy
    if not place_near(tx, x0, y0):
        unplaced.append(text)


label('DAC IN', 'J1', 3.5, -9.0)
label('TO ADC', 'J2', -3.5, -9.0)
label('+15V', 'J3', -0.5, -4.2)
label('0V', 'J3', 2.54, 4.2)
label('-15V', 'J3', 5.6, -4.2)
for rv, name in (('RV1', 'DEPTH C'), ('RV2', 'DEPTH F'), ('RV3', 'TUNE C'), ('RV4', 'TUNE F')):
    label(name, rv, -2.54, 1.9)
label('NOTCH', 'JP1', -0.5, 2.4)
label('CAL', 'JP1', 5.08, 2.4)
for jp in ('JP2', 'JP3', 'JP4'):
    label('x10', jp, 0, 4.6)
label('DRV', 'TP1', 0, -1.9)
label('NBUF', 'TP2', 0, -1.9)
label('GND', 'TP3', 0, -1.9)
label('TWIN-T NOTCH rev A', None, 44.0, 38.5, 0.9)
if unplaced:
    print('silk not placed:', unplaced)

pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(PCB, board)
print('tracks', len(r['tracks']), 'vias', len(r['vias']))
