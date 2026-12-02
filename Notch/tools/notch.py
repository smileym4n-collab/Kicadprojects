import sys
from sch import Sheet

OUT = sys.argv[1]
S = Sheet('Notch', 'Trimmed twin-T notch for DAC THD measurement', 'A3', '2026-11-27', 'A')

FP_R = 'Resistor_SMD:R_0805_2012Metric'
FP_C = 'Capacitor_SMD:C_0805_2012Metric'
FP_C16 = 'Capacitor_SMD:C_0603_1608Metric'
FP_POT = 'Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical'
FP_FILM = 'Capacitor_THT:C_Rect_L7.2mm_W5.0mm_P5.00mm'
FP_EL = 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm'
FP_OP = 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'
FP_H2 = 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical'
FP_H3 = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'
FP_TP = 'TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm'


def mf(mpn, mfr, tol='', note=''):
    d = {'MPN': mpn, 'Manufacturer': mfr}
    if tol:
        d['Tolerance'] = tol
    if note:
        d['Note'] = note
    return d


R_15K = mf('RR1220P-153-D', 'Susumu', '0.5%', 'Thin film. All four from one reel/bag.')
C_10N = mf('MC0805N103F500CT', 'Multicomp Pro', '1%', 'C0G. All four from one reel/bag.')
R_100K = mf('RT0805DRE07100KL', 'Yageo', '0.5%', 'Thin film')
R_18K = mf('RR1220P-183-D', 'Susumu', '0.5%')
R_2K = mf('RR1220P-202-D', 'Susumu', '0.5%')
C_47P = mf('GCM1885C2A470FA16D', 'Murata', '1%', 'C0G, 1608 metric (inventory lists 2012; MPN is 1608)')
C_1U = mf('R82DC4100AA60J', 'KEMET', '5%', 'PET film. Verify body vs footprint (7.2 x 5.0 mm, 5 mm pitch).')
C_100N = mf('MC0603B104K500CT', 'Multicomp Pro', '10%', 'X7R decoupling')
POT = mf('3296W-1-104LF', 'Bourns (or stock generic 3296W-style 100k)', '10%',
         '25-turn cermet. Genuine Bourns preferred for null stability.')


def R(ref, val, x, y, h=False, fields=None, fp=FP_R, above=False, left=False):
    """Resistor. Vertical: pin1 top. Horizontal: pin1 left."""
    if h and above:
        return S.place('Device:R', ref, val, x, y, 90, fp=fp, fields=fields,
                       ref_at=(x - 6.0, y - 3.0), val_at=(x + 1.0, y - 3.0))
    if left:
        return S.place('Device:R', ref, val, x, y, 0, fp=fp, fields=fields,
                       ref_at=(x - 6.0, y - 0.6), val_at=(x - 6.0, y + 1.6))
    if h:
        return S.place('Device:R', ref, val, x, y, 90, fp=fp, fields=fields,
                       ref_at=(x - 2.5, y - 3.2), val_at=(x - 2.5, y + 2.0))
    return S.place('Device:R', ref, val, x, y, 0, fp=fp, fields=fields,
                   ref_at=(x + 2.0, y - 0.6), val_at=(x + 2.0, y + 1.6))


def C(ref, val, x, y, h=False, fields=None, fp=FP_C, left=False):
    if left:
        return S.place('Device:C', ref, val, x, y, 0, fp=fp, fields=fields,
                       ref_at=(x - 6.5, y - 0.6), val_at=(x - 6.5, y + 1.6))
    if h:
        return S.place('Device:C', ref, val, x, y, 90, fp=fp, fields=fields,
                       ref_at=(x - 2.5, y - 4.0), val_at=(x - 2.5, y + 3.0))
    return S.place('Device:C', ref, val, x, y, 0, fp=fp, fields=fields,
                   ref_at=(x + 2.2, y - 0.6), val_at=(x + 2.2, y + 1.6))


def OP(ref, unit, x, y, desc):
    return S.place('Amplifier_Operational:OPA1656ID', ref, 'OPA1656ID', x, y, 0, unit=unit, fp=FP_OP,
                   fields=mf('OPA1656IDR', 'Texas Instruments', note=desc),
                   ref_at=(x + 1.5, y - 6.5), val_at=(x + 1.5, y - 4.5))


def gnd(x, y):
    S.power('GND', x, y)


T = S.text
# ---------------------------------------------------------------- title
T('Trimmed twin-T notch  |  DAC THD residual analyser', 15, 10, 3.2, True)
T('OPA1656 buffered drive  /  orthogonal DEPTH + TUNE trims  /  ×1–×1000 residual gain  /  CAL path  /  UCA222 line input', 15, 16, 1.6)

# ================================================================ 01 INPUT
T('01   Input buffer and inverter', 15, 26, 2.0, True)
j1 = S.place('Notch:RCA_Jack', 'J1', 'DAC IN', 22.86, 53.34, 180, mirror='x',
             fp='Notch:Jack_RCA_SameSky_RCJ-01x_Horizontal', datasheet='https://www.sameskydevices.com/product/resource/rcj-01.pdf',
             ref_at=(17, 47), val_at=(17, 49.2),
             fields=mf('RCJ-013', 'Same Sky', note='RCA right angle, white. Pin 1 sleeve, pin 2 tip.'))
S.wire(j1['1'], (j1['1'][0], 63.5)); gnd(j1['1'][0], 63.5)
S.wire(j1['2'], (38.1, 53.34))
r1 = R('R1', '100k', 38.1, 60.96, fields=R_100K)
S.wire((38.1, 53.34), r1['1']); S.wire(r1['2'], (38.1, 67.31)); gnd(38.1, 67.31)
r2 = R('R2', '1k', 48.26, 53.34, h=True, fields=mf('RR1220P-102-D', 'Susumu', '0.5%', 'Input current limit'))
S.wire((38.1, 53.34), r2['1'])
u1a = OP('U1', 1, 68.58, 55.88, 'A: input follower. B: inverter for trim drive.')
S.wire(r2['2'], u1a['3'])
S.wire(u1a['1'], (81.28, 55.88))
S.wire((81.28, 55.88), (81.28, 64.77), (58.42, 64.77), (58.42, u1a['2'][1]), u1a['2'])
S.label('DRV', 101.6, 55.88)

u1b = OP('U1', 2, 68.58, 88.9, '')
r3 = R('R3', '47k', 48.26, u1b['6'][1], h=True, fields=mf('RR1220P-473-D', 'Susumu', '0.5%'))
S.wire((38.1, r3['1'][1]), r3['1']); S.label('DRV', 38.1, r3['1'][1])
S.wire(r3['2'], (58.42, r3['2'][1]), u1b['6'])
r4 = R('R4', '47k', 68.58, 99.06, h=True, fields=mf('RR1220P-473-D', 'Susumu', '0.5%'))
S.wire((58.42, r3['2'][1]), (58.42, 99.06), r4['1'])
S.wire(r4['2'], (81.28, 99.06), (81.28, 88.9), u1b['7'])
S.wire((81.28, 88.9), (91.44, 88.9)); S.label('DRV_INV', 91.44, 88.9)
S.wire(u1b['5'], (55.88, u1b['5'][1])); gnd(55.88, u1b['5'][1])
tp1 = S.place('Connector:TestPoint', 'TP1', 'DRV', 91.44, 50.8, 0, fp=FP_TP, in_bom=False, ref_at=(93.5, 47.5), val_at=(93.5, 49.7))
S.wire((91.44, 50.8), (91.44, 55.88))
T('R1 holds DRV at 0 V with J1 unplugged. R2 limits input-clamp current if a', 15, 106, 1.2)
T('source is live while the board is unpowered. The DAC sees about 100 kΩ.', 15, 109, 1.2)
T('Input is DC-coupled: the DAC offset passes to the notch (DC gain there is 1).', 15, 112, 1.2)

# ================================================================ 02 TWIN-T
T('02   Twin-T and null trims', 110, 26, 2.0, True)
xb = 124.46            # DRV bus
yr, yc = 43.18, 73.66  # R arm, C arm
S.wire((81.28, 55.88), (xb, 55.88))
S.wire((xb, yr), (xb, 55.88), (xb, yc))
r5 = R('R5', '15k', 135.89, yr, h=True, fields=R_15K)
r6 = R('R6', '15k', 161.29, yr, h=True, fields=R_15K)
S.wire((xb, yr), r5['1'])
xrt = 148.59
S.wire(r5['2'], (xrt, yr), r6['1'])
c1 = C('C1', '10n', 144.78, 52.07, fields=C_10N, left=True)
c2 = C('C2', '10n', 152.4, 52.07, fields=C_10N)
S.wire((xrt, yr), (xrt, c1['1'][1]))
S.wire(c1['1'], (xrt, c1['1'][1]), c2['1'])
S.wire(c1['2'], (xrt, c1['2'][1]), c2['2'])
S.wire((xrt, c1['2'][1]), (xrt, 59.69)); gnd(xrt, 59.69)
S.label('RT', xrt, yr)
c3 = C('C3', '10n', 135.89, yc, h=True, fields=C_10N)
c4 = C('C4', '10n', 161.29, yc, h=True, fields=C_10N)
S.wire((xb, yc), c3['1'])
xct = 148.59
S.wire(c3['2'], (xct, yc), c4['1'])
S.label('CT', xct, yc)
xn = 177.8
S.wire(r6['2'], (xn, yr)); S.wire(c4['2'], (xn, yc))
S.wire((xn, yr), (xn, 58.42), (xn, yc))
# R/2 leg
r7 = R('R7', '15k', 135.89, 86.36, fields=R_15K, left=True)
r8 = R('R8', '15k', 143.51, 86.36, fields=R_15K)
ytop = r7['1'][1]
S.wire((xct, yc), (xct, ytop), (xct, 99.06))
S.wire(r7['1'], r8['1'], (xct, ytop))
S.wire(r7['2'], (139.7, r7['2'][1]), r8['2'])
S.wire((139.7, r7['2'][1]), (139.7, 93.98)); gnd(139.7, 93.98)
# trims
ybus = 99.06
pots = [('RV1', 'DEPTH COARSE', 'R', 'R9', '470k', mf('RT0805FRE07470KL', 'Yageo', '1%', 'Thin film')),
        ('RV2', 'DEPTH FINE', 'R', 'R10', '2.2M', mf('RC0805FR-072M2L', 'Yageo', '1%')),
        ('RV3', 'TUNE COARSE', 'C', 'C5', '330p', mf('GMC21CG331J50NT', 'Cal-Chip', '5%', 'C0G')),
        ('RV4', 'TUNE FINE', 'C', 'C6', '47p', C_47P)]
x0 = 134.62
for k, (rv, name, kind, ref, val, fl) in enumerate(pots):
    x = x0 + k * 22.86
    p = S.place('Device:R_Potentiometer_Trim', rv, '100k', x, 119.38, 0, fp=FP_POT, fields=POT,
                ref_at=(x - 8.0, 118.2), val_at=(x - 8.0, 120.4), ref_rot=0)
    T(name, x - 4.5, 131.5, 1.1, True)
    S.wire(p['1'], (x, 110.49)); S.label('DRV', x, 110.49)
    S.wire(p['3'], (x, 128.27)); S.label('DRV_INV', x, 128.27)
    xe = x + 7.62
    if kind == 'R':
        e = R(ref, val, xe, 107.95, fields=fl)
    else:
        e = C(ref, val, xe, 107.95, fields=fl, fp=FP_C16 if val == '47p' else FP_C)
    S.wire(p['2'], (xe, p['2'][1]), e['2'])
    S.wire(e['1'], (xe, ybus))
xs = sorted([x0 + k * 22.86 + 7.62 for k in range(4)] + [xct])
S.wire(*[(xx, ybus) for xx in xs])
T('Pot ends go to DRV (top) and DRV_INV (bottom). Mid-travel = no injection.', 110, 135, 1.2)

# notch buffer
u2a = OP('U2', 1, 195.58, 60.96, 'A: notch output follower. B: residual gain stage 1.')
S.wire((xn, 58.42), u2a['3'])
S.wire(u2a['1'], (205.74, 60.96), (205.74, 68.58), (185.42, 68.58), (185.42, u2a['2'][1]), u2a['2'])
S.label('NOTCH', 181.61, 58.42)
S.label('NBUF', 215.9, 60.96)

T('Twin-T: R5 R6 = R, C1+C2 = 2C, C3 C4 = C, R7‖R8 = R/2.  f0 = 1/(2πRC) = 1061 Hz;', 110, 140, 1.2)
T('with the trim network loading CT the nominal null is about 1071 Hz (1060–1082 Hz over tolerances).', 110, 143, 1.2)
T('Wiper current into CT is in phase with DRV (RV1/RV2 via R9/R10) or 90° from it (RV3/RV4 via C5/C6),', 110, 146, 1.2)
T('so DEPTH and TUNE move the residual at right angles and do not interact.', 110, 149, 1.2)
T('Untrimmed best null (model): 0.5% R / 1% C median 65 dB (57–80); all 0.1% median 83 dB; 1% R / 5% C median 52 dB.', 110, 152, 1.2)

# ================================================================ 03 SELECT + STAGE 1
T('03   Residual / CAL select and gain', 222, 26, 2.0, True)
jp1 = S.place('Jumper:Jumper_3_Open', 'JP1', 'NOTCH | CAL', 233.68, 60.96, 0, fp=FP_H3,
              ref_at=(229.5, 55.5), val_at=(229.5, 57.6))
S.wire((205.74, 60.96), jp1['1'])
T('1–2 NOTCH   2–3 CAL', 227, 70.5, 1.1)
# CAL divider from DRV
r11 = R('R11', '47k', 251.46, 50.8, fields=mf('RG2012P-473-B-T5', 'Susumu', '0.1%', 'CAL divider top'))
r12 = R('R12', '523R', 251.46, 68.58, fields=mf('ERA-6AEB5230V', 'Panasonic', '0.1%', 'CAL divider bottom'))
S.wire(r11['1'], (251.46, 43.18)); S.label('DRV', 251.46, 43.18)
S.wire(r11['2'], (251.46, 60.96), r12['1'])
S.wire(jp1['3'], (251.46, 60.96))
S.wire(r12['2'], (251.46, 74.93)); gnd(251.46, 74.93)
S.label('CAL', 241.3, 60.96)
T('CAL = DRV × (523‖100k)/(47k + 523‖100k) = −39.21 dB', 256, 63, 1.1)
# coupling + stage 1
S.wire(jp1['2'], (233.68, 83.82))
c7 = C('C7', '1u', 241.3, 83.82, h=True, fields=C_1U, fp=FP_FILM)
S.wire((233.68, 83.82), c7['1'])
xa = 254.0
r13 = R('R13', '100k', xa, 91.44, fields=R_100K)
S.wire(c7['2'], (xa, 83.82))
S.wire((xa, 83.82), r13['1']); S.wire(r13['2'], (xa, 97.79)); gnd(xa, 97.79)


def stage(ref, unit, x, y, rf, rg, cf, jp, inp, out_end, desc=''):
    """Non-inverting ×1/×10 stage. inp: point on the input wire (left)."""
    u = OP(ref, unit, x, y, desc)
    plus, minus, out = (('3', '2', '1') if unit == 1 else ('5', '6', '7'))
    S.wire(inp, (inp[0], u[plus][1]), u[plus]) if inp[1] != u[plus][1] else S.wire(inp, u[plus])
    xl, xr = x - 10.16, x + 12.7
    yf = y + 12.7
    rfp = R(rf, '18k', x + 1.27, yf, h=True, fields=R_18K, above=True)
    cfp = C(cf, '47p', x + 1.27, yf + 7.62, h=True, fields=C_47P, fp=FP_C16)
    S.wire(u[minus], (xl, u[minus][1]), (xl, yf), rfp['1'])
    S.wire((xl, yf), (xl, yf + 7.62), cfp['1'])
    S.wire(u[out], (xr, y), (xr, yf), rfp['2'])
    S.wire((xr, yf), (xr, yf + 7.62), cfp['2'])
    rgp = R(rg, '2k', xl - 5.08, yf + 5.08, fields=R_2K)
    S.wire((xl, yf), (xl - 5.08, yf), rgp['1'])
    j = S.place('Jumper:Jumper_2_Open', jp, '×10', xl - 5.08, yf + 15.24, 270, fp=FP_H2,
                ref_at=(xl - 13.5, yf + 14.0), val_at=(xl - 13.5, yf + 16.2))
    S.wire(rgp['2'], j['1'])
    S.wire(j['2'], (xl - 5.08, yf + 22.86)); gnd(xl - 5.08, yf + 22.86)
    S.wire((xr, y), out_end)
    return u


stage('U2', 2, 279.4, 86.36, 'R14', 'R15', 'C8', 'JP2', (xa, 83.82), (304.8, 86.36))
S.label('A1', 304.8, 86.36)
T('Stage 1', 268, 78, 1.27, True)

# ================================================================ 04 STAGES 2,3 + OUTPUT
T('04   Gain stages 2–3 and output', 222, 128, 2.0, True)
ys = 144.78
S.wire((226.06, ys), (233.68, ys)); S.label('A1', 226.06, ys)
c9 = C('C9', '1u', 237.49, ys, h=True, fields=C_1U, fp=FP_FILM)
S.wire((233.68, ys), c9['1'])
r16 = R('R16', '100k', 246.38, ys + 7.62, fields=R_100K)
S.wire(c9['2'], (246.38, ys), r16['1']); S.wire(r16['2'], (246.38, ys + 13.97)); gnd(246.38, ys + 13.97)
stage('U3', 1, 271.78, ys, 'R17', 'R18', 'C10', 'JP3', (246.38, ys), (299.72, ys))
S.label('A2', 292.1, ys)

c11 = C('C11', '1u', 307.34, ys, h=True, fields=C_1U, fp=FP_FILM)
S.wire((299.72, ys), c11['1'])
r19 = R('R19', '100k', 316.23, ys + 7.62, fields=R_100K)
S.wire(c11['2'], (316.23, ys), r19['1']); S.wire(r19['2'], (316.23, ys + 13.97)); gnd(316.23, ys + 13.97)
stage('U3', 2, 341.63, ys, 'R20', 'R21', 'C12', 'JP4', (316.23, ys), (363.22, ys))
r22 = R('R22', '100R', 368.3, ys, h=True, fields=mf('RR1220P-101-D', 'Susumu', '0.5%', 'Isolates cable capacitance'))
S.wire((363.22, ys), r22['1']); S.label('A3', 358.14, ys)
j2 = S.place('Notch:RCA_Jack', 'J2', 'RESIDUAL OUT', 393.7, ys, 0,
             fp='Notch:Jack_RCA_SameSky_RCJ-01x_Horizontal', datasheet='https://www.sameskydevices.com/product/resource/rcj-01.pdf',
             ref_at=(390, ys - 7), val_at=(390, ys - 4.8),
             fields=mf('RCJ-012', 'Same Sky', note='RCA right angle, red. To UCA222 line in. Pin 1 sleeve, pin 2 tip.'))
S.wire(r22['2'], j2['2'])
S.wire(j2['1'], (393.7, ys + 8.89)); gnd(393.7, ys + 8.89)
tp2 = S.place('Connector:TestPoint', 'TP2', 'NBUF', 213.36, 50.8, 0, fp=FP_TP, in_bom=False, ref_at=(215, 47.5), val_at=(215, 49.7))
S.wire((213.36, 50.8), (213.36, 60.96))
T('JP2 / JP3 / JP4 each give ×10 when fitted: residual gain ×1, ×10, ×100, ×1000.', 226, 185, 1.2)
T('Each stage is DC-coupled (gain leg to GND) so its gain is flat: 1+18k/2k = 10.00 (±0.1 dB).', 226, 188, 1.2)
T('C7 C9 C11 with 100k: 1.6 Hz high-pass between stages blocks offset build-up (<0.001 dB at 1 kHz).', 226, 191, 1.2)
T('47p across 18k: 188 kHz per stage (−0.05 dB at 20 kHz). R22 isolates the cable.', 226, 194, 1.2)
T('Outputs can swing ±14 V. Start at ×1 and raise gain only after nulling.', 226, 197, 1.2)

# ================================================================ 05 POWER
T('05   External ±15 V supply and decoupling', 15, 158, 2.0, True)
j3 = S.place('Connector_Generic:Conn_01x03', 'J3', '±15 V IN', 25.4, 185.42, 180, mirror='x',
             fp='Connector_Molex:Molex_KK-254_AE-6410-03A_1x03_P2.54mm_Vertical',
             fields=mf('MC34631', 'Multicomp Pro', note='Verify vs KK-254 footprint. 1 = +15 V, 2 = 0 V, 3 = -15 V'),
             ref_at=(17, 177.5), val_at=(17, 179.7))
yP, yG, yN = 172.72, 189.23, 205.74
S.wire(j3['1'], (35.56, j3['1'][1]), (35.56, yP))
S.wire(j3['3'], (35.56, j3['3'][1]), (35.56, yN))
S.wire(j3['2'], (40.64, j3['2'][1]), (40.64, yG))
D_FL = mf('SS14+', 'Multicomp Pro', note='40 V 1 A Schottky, SMA. Reverse-polarity clamp. Use a current-limited bench supply.')
EL_FL = mf('EEUFR1H470B', 'Panasonic', '20%', 'FR series 47u / 50 V')
cols = []
# clamps
d1 = S.place('Device:D_Schottky', 'D1', 'SS14', 50.8, 180.98, 270, fp='Diode_SMD:D_SMA',
             fields=D_FL, ref_at=(53, 179.5), val_at=(53, 181.7))
d2 = S.place('Device:D_Schottky', 'D2', 'SS14', 50.8, 197.48, 270, fp='Diode_SMD:D_SMA',
             fields=D_FL, ref_at=(53, 196), val_at=(53, 198.2))
c13 = S.place('Device:C_Polarized', 'C13', '47u', 66.04, 180.98, 0, fp=FP_EL, fields=EL_FL,
              ref_at=(68.3, 179.5), val_at=(68.3, 181.7))
c14 = S.place('Device:C_Polarized', 'C14', '47u', 66.04, 197.48, 0, fp=FP_EL, fields=EL_FL,
              ref_at=(68.3, 196), val_at=(68.3, 198.2))
tops = [d1['1'], c13['1']]; mids_hi = [d1['2'], c13['2']]; mids_lo = [d2['1'], c14['1']]; bots = [d2['2'], c14['2']]
xu0 = 88.9
for k, (u, note) in enumerate([('U1', 'C15 C16 at U1 pins 8 / 4'), ('U2', 'C17 C18 at U2 pins 8 / 4'), ('U3', 'C19 C20 at U3 pins 8 / 4')]):
    xu = xu0 + k * 30.48
    pu = S.place('Amplifier_Operational:OPA1656ID', u, 'OPA1656ID', xu + 2.54, yG, 0, unit=3, fp=FP_OP,
                 fields=mf('OPA1656IDR', 'Texas Instruments'), ref_at=(xu + 1.5, yG - 1), val_at=(xu + 1.5, yG + 1.2), hide_val=True)
    ca = C(f'C{15 + 2 * k}', '100n', xu + 12.7, 180.98, fields=C_100N, fp=FP_C16)
    cb = C(f'C{16 + 2 * k}', '100n', xu + 12.7, 197.48, fields=C_100N, fp=FP_C16)
    tops += [pu['8'], ca['1']]; mids_hi.append(ca['2']); mids_lo.append(cb['1']); bots += [pu['4'], cb['2']]
    T(note, xu - 4, 167.5, 1.1)
# vertical stubs to rails and GND
for p in tops:
    S.wire(p, (p[0], yP))
for p in mids_hi + mids_lo:
    S.wire(p, (p[0], yG))
for p in bots:
    S.wire(p, (p[0], yN))
xs_t = sorted({35.56} | {p[0] for p in tops} | {182.88})
xs_g = sorted({40.64, 45.72} | {p[0] for p in mids_hi + mids_lo} | {182.88})
xs_b = sorted({35.56} | {p[0] for p in bots} | {182.88})
S.wire(*[(x, yP) for x in xs_t]); S.wire(*[(x, yG) for x in xs_g]); S.wire(*[(x, yN) for x in xs_b])
S.power('+15V', 182.88, yP); S.power('-15V', 182.88, yN, 180); gnd(182.88, yG)
S.flag(35.56, yP); S.wire((40.64, yG), (40.64, 186.69)); S.flag(40.64, 186.69)
S.wire((35.56, yN), (30.48, yN)); S.flag(30.48, yN)
tp3 = S.place('Connector:TestPoint', 'TP3', 'GND', 45.72, 193.04, 180, fp=FP_TP, in_bom=False, ref_at=(41.5, 197.5), val_at=(41.5, 199.7), ref_rot=0)
S.wire((45.72, 193.04), (45.72, yG))
T('D1 D2 clamp a reversed supply (bench current limit ~100 mA). C13 C14 bulk at J3.', 15, 214, 1.2)
T('Each OPA1656 gets 100 nF from each rail to GND right at its pins. One solid GND plane.', 15, 217, 1.2)


# ================================================================ NOTES
T('Build, trim and measure', 15, 228, 2.0, True)
L = [
 'Tolerances: R5–R8 0.5% thin film, C1–C4 1% C0G (2% at most), one batch each. Tighter parts only shrink the trim used; they do not deepen the null.',
 'C1–C4 and C5/C6 must be C0G. Keep J1 shield, J2 shield and the supply 0 V on the one GND plane.',
 '1.  Power from a current-limited ±15 V supply. JP1 = NOTCH, JP2–JP4 open (×1), all four trimmers at mid-travel (25-turn: end stop, then back 12.5 turns).',
 '2.  Play a sine at −6 dBFS. Sweep it in 1 Hz steps between 1055 and 1090 Hz and stay on the deepest null. Avoid exact multiples of 1 kHz.',
 '3.  Null with DEPTH COARSE, then TUNE COARSE, then repeat. The two act at right angles, so one or two passes are enough. Finish with the FINE pair.',
 '4.  Fit JP2, then JP3 and JP4, as the residual falls. Keep the residual peak at the UCA222 below about −6 dBFS.',
 '5.  Measure: JP1 = CAL at gain G_C for the fundamental, then JP1 = NOTCH at gain G_N for the harmonics. Retouch TUNE FINE if the null drifts.',
 'THD_n (dB) = L_notch(n·f) − L_cal(f) − 20·log(G_N/G_C) − 39.21 − H(n), with H(n) from the table. Temperature drift moves the null along TUNE only.',
]
for i, s in enumerate(L):
    T(s, 15, 234 + i * 3.4, 1.2)
T('Twin-T response at harmonics (theory, ±0.05 dB over tolerances)', 15, 264, 1.3, True)
H = [('H2', '−9.23'), ('H3', '−5.31'), ('H4', '−3.53'), ('H5', '−2.55'), ('H6', '−1.95'), ('H7', '−1.55'), ('H8', '−1.28'), ('H9', '−1.08'), ('H10', '−0.94'), ('20 kHz', '−0.41')]
for i, (h, v) in enumerate(H):
    T(h, 15 + i * 22, 268.5, 1.2, True); T(v + ' dB', 15 + i * 22, 271.5, 1.2)

# mounting holes (PCB only, not in BOM)
for k, (x, y) in enumerate([(330.2, 236.22), (345.44, 236.22), (360.68, 236.22), (375.92, 236.22)], 1):
    S.place('Mechanical:MountingHole', f'H{k}', 'M3', x, y, 0, fp='MountingHole:MountingHole_3.2mm_M3',
            in_bom=False, ref_at=(x + 2.5, y - 1), val_at=(x + 2.5, y + 1.2))
T('H1–H4: M3 mounting holes, unplated, not connected', 328, 241, 1.2)

S.write(OUT)
print('ok')
