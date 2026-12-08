"""Generate BTL_Interface.kicad_sch (deterministic symbol UUIDs).

Usage: python3 tools/btl.py BTL_Interface.kicad_sch
Design and calculations: DESIGN-NOTES.md, tools/calc.py.
"""
import sys
from sch import Sheet

OUT = sys.argv[1]
S = Sheet('BTL_Interface', 'BTL Class-D measurement interface', 'A3', '2026-12-04', 'A')

FP_R = 'Resistor_SMD:R_0805_2012Metric'
FP_C = 'Capacitor_SMD:C_0805_2012Metric'
FP_C16 = 'Capacitor_SMD:C_0603_1608Metric'
FP_FILM = 'Capacitor_THT:C_Rect_L7.2mm_W7.2mm_P5.00mm_FKS2_FKP2_MKS2_MKP2'
FP_EL = 'Capacitor_THT:CP_Radial_D5.0mm_P2.00mm'
FP_OP = 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'
FP_W1 = 'Connector_Wire:SolderWire-0.5sqmm_1x01_D0.9mm_OD2.1mm'
FP_W2 = 'Connector_Wire:SolderWire-0.5sqmm_1x02_P4.6mm_D0.9mm_OD2.1mm'


def mf(mpn, mfr, tol='', note=''):
    d = {'MPN': mpn, 'Manufacturer': mfr}
    if tol:
        d['Tolerance'] = tol
    if note:
        d['Note'] = note
    return d


TF01 = lambda mpn='', note='Thin film 0.1 %, <= 25 ppm/K. Leg-to-leg match sets CMRR.': mf(mpn or 'TBD (buy)', 'Susumu / Panasonic / Yageo', '0.1%', note)
R_1K = mf('RR1220P-102-D', 'Susumu', '0.5%', 'Thin film')
R_2K = mf('RR1220P-202-D', 'Susumu', '0.5%', 'Thin film')
R_4K7 = mf('RT0805BRD074K7L', 'Yageo', '0.1%', 'Thin film. R26-R29 matched set: sets CMRR.')
C_1N = mf('GRM2165C1H102FA01', 'Murata', '1%', 'C0G. C3/C4 from one reel: matched RC pole.')
C_680P = mf('TBD C0G 680p 1%', '', '1%', 'C0G. C5/C6 from one reel.')
C_4N7 = mf('TBD C0G 4n7', '', '2%', 'C0G')
C_470P = mf('TBD C0G 470p', '', '2%', 'C0G')
C_100N = mf('TBD X7R 100n 50V', '', '10%', 'X7R decoupling, 1608 metric')
C_FILM = mf('MKS2C042201K00KSSD', 'WIMA', '10%',
            'PET film 2u2 / 63 V, 5 mm pitch (inventory: 2). Verify body vs footprint. PP film also fine.')
EL = mf('EEUFR1H220B', 'Panasonic', '20%', 'FR 22u / 50 V, 5 mm dia, 2 mm pitch')


def R(ref, val, x, y, h=False, fields=None, fp=FP_R):
    """Vertical: pin 1 top.  Horizontal: pin 1 left."""
    if h:
        return S.place('Device:R', ref, val, x, y, 90, fp=fp, fields=fields,
                       ref_at=(x - 2.5, y - 3.2), val_at=(x - 2.5, y + 2.0))
    return S.place('Device:R', ref, val, x, y, 0, fp=fp, fields=fields,
                   ref_at=(x + 2.0, y - 0.6), val_at=(x + 2.0, y + 1.6))


def C(ref, val, x, y, h=False, fields=None, fp=FP_C):
    if h:
        return S.place('Device:C', ref, val, x, y, 90, fp=fp, fields=fields,
                       ref_at=(x - 2.5, y - 4.0), val_at=(x - 2.5, y + 3.0))
    return S.place('Device:C', ref, val, x, y, 0, fp=fp, fields=fields,
                   ref_at=(x + 2.2, y - 0.6), val_at=(x + 2.2, y + 1.6))


def OP(ref, unit, x, y, mirror=None, note=''):
    return S.place('Amplifier_Operational:OPA1656ID', ref, 'OPA1656ID', x, y, 0, unit=unit, fp=FP_OP,
                   mirror=mirror, fields=mf('OPA1656IDR', 'Texas Instruments', note=note),
                   ref_at=(x + 1.5, y - 6.5), val_at=(x + 1.5, y - 4.5))


def gnd(x, y):
    S.power('GND', x, y)


T = S.text

# ---------------------------------------------------------------- title
T('BTL Class-D measurement interface', 15, 10, 3.2, True)
T('Differential input  /  0 to −30 dB in 6 dB steps, +20 dB gain  /  RC + 3-pole active low-pass (−65 dB at 450 kHz)  /  '
  'single-ended out to UCA222 or Notch analyser', 15, 16, 1.6)
T('IN− IS NOT GROUND.  GND (J3) goes to the amplifier board ground, never to a speaker terminal.', 15, 20.5, 1.6, True)

# ================================================================ 01 INPUT AND RANGE
T('01   AC coupling, RC pre-filter and range divider (one per leg)', 15, 27, 2.0, True)

XS, YS = 113.03, 129.54          # S1 centre (mirrored: throws on the left, commons on the right)
s1 = S.place('BTL_Interface:Lorlin_CK1050', 'S1', 'RANGE', XS, YS, 0, mirror='y',
             fp='BTL_Interface:Lorlin_CK_2P6W_PCB', datasheet='https://www.farnell.com/datasheets/1754082.pdf',
             fields=mf('CK1050', 'Lorlin', note='2-pole 6-way NON-SHORTING, PCB pins, 30 deg (CPC / Farnell 1123696). '
                       'Pins = Lorlin terminals: A switches ways 1-6, C ways 7-12. Position 1 = fully anticlockwise. '
                       'Check A-1 / C-7 continuity at position 1 before fitting.'),
             ref_at=(XS - 4, YS - 19.5), val_at=(XS - 4, YS - 17.3))
XC = 69.85                        # divider column
taps = ['/1', '/2', '/4', '/8', '/16', '/32']
chain = [('49k9', 'R3', 'R9'), ('24k9', 'R4', 'R10'), ('12k4', 'R5', 'R11'),
         ('6k19', 'R6', 'R12'), ('3k09', 'R7', 'R13'), ('3k09', 'R8', 'R14')]


def leg(name, jref, cin, rs, cf, idx, y0, pins, xtap):
    """One input leg. y0 = node B (tap /1). pins = switch throw pin numbers for /1../32."""
    j = S.place('Connector_Generic:Conn_01x01', jref, name, 20.32, y0, 180, fp=FP_W1,
                fields=mf('TBD 4 mm socket', '', note={'J1': 'Red panel socket, wired to pad',
                                                        'J2': 'YELLOW panel socket (not black), wired to pad'}[jref]),
                ref_at=(13, y0 - 4.5), val_at=(13, y0 - 2.3))
    c = C(cin, '2u2 / 63V', 33.02, y0, h=True, fields=C_FILM, fp=FP_FILM)
    r = R(rs, '1k', 45.72, y0, h=True, fields=R_1K)
    S.wire(j['1'], c['1']); S.wire(c['2'], r['1']); S.wire(r['2'], (XC, y0))
    cc = C(cf, '1n C0G', 57.15, y0 + 5.08, fields=C_1N)
    S.wire((57.15, y0), cc['1']); S.wire(cc['2'], (57.15, y0 + 10.16)); gnd(57.15, y0 + 10.16)
    nodes = []
    for k, (val, ra, rb) in enumerate(chain):
        yk = y0 + 10.16 * k
        nodes.append(yk)
        rr = R([ra, rb][idx], val, XC, yk + 5.08,
               fields=TF01(note='Thin film 0.1 %, <= 25 ppm/K. Matched to the other leg: sets CMRR.'))
        S.wire((XC, yk), rr['1'])
        if k == 5:
            S.wire(rr['2'], (XC, yk + 12.7)); gnd(XC, yk + 12.7)
        else:
            S.wire(rr['2'], (XC, yk + 10.16))
    for k, yk in enumerate(nodes):
        p = s1[pins[k]]
        S.wire((XC, yk), (xtap[k], yk), (xtap[k], p[1]), p)
        T(taps[k], xtap[k] + 0.6, yk - 2.2, 1.1)


xpin = s1['6'][0]
# Leg + : chain above S1, taps fan to throws 1-6 (tap /1 nearest the switch)
leg('IN+', 'J1', 'C1', 'R1', 'C3', 0, 43.18, ['6', '5', '4', '3', '2', '1'],
    [xpin - 5.08 - 2.54 * k for k in range(6)])
# Leg - : chain below S1, taps fan to throws 7-12
leg('IN−', 'J2', 'C2', 'R2', 'C4', 1, 157.48, ['12', '11', '10', '9', '8', '7'],
    [xpin - 17.78 + 2.54 * k for k in range(6)])
T('Divider R3–R8 / R9–R14: 0.1 % thin film, the two legs matched (CMRR).', 15, 228, 1.2)
T('C1 C2 with ≈100 kΩ: 0.72 Hz (−0.005 dB at 20 Hz).  R1/C3, R2/C4: 159 kHz pre-filter ahead of any active part.', 15, 231, 1.2)
T('Taps: /1 0 dB, /2 −6.04, /4 −12.08, /8 −18.12, /16 −24.14, /32 −30.16 dB (calibrate).', 15, 234, 1.2)
T('S1 position 1 (fully anticlockwise) = /32, least sensitive; each click clockwise adds 6 dB, position 6 = /1.', 15, 240, 1.2, True)
T('Max: 50 V DC per leg (C1/C2 63 V).  ±40 V peak per leg vs GND on any range (OPA1656 input current < 10 mA).', 15, 237, 1.2)

# ================================================================ 02 INSTRUMENTATION AMP INPUT STAGE
T('02   Input stage ×1 / ×10', 132, 84, 2.0, True)
pa = s1['A']; pb = s1['C']          # commons: A = ways 1-6 (IN+), C = ways 7-12 (IN−)
r21 = R('R21', '2k', pa[0] + 7.62, pa[1], h=True, fields=R_2K)
r22 = R('R22', '2k', pb[0] + 7.62, pb[1], h=True, fields=R_2K)
S.wire(pa, r21['1']); S.wire(pb, r22['1'])
XU = 160.02
u1a = OP('U1', 1, XU, 101.6, note='A/B: input stage. Unity-gain stable.')
u1b = OP('U1', 2, XU, 157.48, mirror='x')
S.wire(r21['2'], (147.32, r21['2'][1]), (147.32, u1a['3'][1]), u1a['3'])
S.wire(r22['2'], (144.78, r22['2'][1]), (144.78, u1b['5'][1]), u1b['5'])
xf = 149.86; xo = 170.18
yfa, yfb = 111.76, 147.32
S.wire(u1a['2'], (xf, u1a['2'][1]), (xf, yfa))
S.wire(u1b['6'], (xf, u1b['6'][1]), (xf, yfb))
r23 = R('R23', '1k', XU, yfa, h=True, fields=R_1K)
r24 = R('R24', '1k', XU, yfb, h=True, fields=R_1K)
S.wire((xf, yfa), r23['1']); S.wire(r23['2'], (xo, yfa), (xo, u1a['1'][1]))
S.wire(u1a['1'], (xo, u1a['1'][1]))
S.wire((xf, yfb), r24['1']); S.wire(r24['2'], (xo, yfb), (xo, u1b['7'][1]))
S.wire(u1b['7'], (xo, u1b['7'][1]))
s2 = S.place('Switch:SW_SPST', 'S2', 'GAIN ×10', xf, 121.92, 90,
             fields=mf('TBD toggle', '', note='Closed = ×10. Mount on the PCB next to R25: these are op-amp inverting inputs.'),
             ref_at=(163.0, 117.5), val_at=(163.0, 119.7))
r25 = R('R25', '220R', xf, 137.16, fields=mf('RT0805FRE10220RL', 'Yageo', '1%', 'Thin film. Gain = 1 + 2·1k/220 = 10.09'))
top, bot = sorted([s2['1'], s2['2']], key=lambda p: p[1])
S.wire((xf, yfa), top); S.wire(bot, r25['1']); S.wire(r25['2'], (xf, yfb))
T('Common-mode gain is 1 in both settings; S2 only changes the differential gain.', 112, 172, 1.2)

# ================================================================ 03 DIFFERENCE AMP + LOW-PASS
T('03   Difference amp (pole 49.8 kHz) + MFB low-pass (53.5 kHz, Q 1.05)', 182, 96, 2.0, True)
XU2 = 215.9
u2a = OP('U2', 1, XU2, 129.54, mirror='x', note='A: difference amp. B: MFB low-pass.')
yn, yp = u2a['2'][1], u2a['3'][1]     # mirrored: -IN on top
S.wire((xo, u1a['1'][1]), (185.42, u1a['1'][1]), (185.42, yn))
r26 = R('R26', '4k7', 193.04, yn, h=True, fields=R_4K7)
S.wire((185.42, yn), r26['1']); S.wire(r26['2'], u2a['2'])
S.wire((xo, u1b['7'][1]), (182.88, u1b['7'][1]), (182.88, yp))
r28 = S.place('Device:R', 'R28', '4k7', 193.04, yp, 90, fp=FP_R, fields=R_4K7, ref_at=(188.5, yp + 2.2), val_at=(193.5, yp + 2.2))
S.wire((182.88, yp), r28['1']); S.wire(r28['2'], u2a['3'])
# feedback R27 || C5 above
xl, xr = 200.66, 231.14
r27 = R('R27', '4k7', XU2, 116.84, h=True, fields=R_4K7)
c5 = C('C5', '680p C0G', XU2, 106.68, h=True, fields=C_680P)
S.wire((xl, yn), (xl, 116.84), r27['1']); S.wire((xl, 116.84), (xl, 106.68), c5['1'])
S.wire(r27['2'], (xr, 116.84)); S.wire(c5['2'], (xr, 106.68), (xr, 116.84), (xr, u2a['1'][1]))
S.wire(u2a['1'], (xr, u2a['1'][1]))
# reference leg R29 || C6 to GND
r29 = S.place('Device:R', 'R29', '4k7', 200.66, yp + 7.62, 0, fp=FP_R, fields=R_4K7, ref_at=(194.5, yp + 6.8), val_at=(194.5, yp + 9.0))
c6 = C('C6', '680p C0G', 207.01, yp + 7.62, fields=C_680P)
S.wire((200.66, yp), r29['1'])
S.wire((200.66, yp + 2.54), (207.01, yp + 2.54), c6['1'])
S.wire(r29['2'], (200.66, yp + 13.97)); S.wire(c6['2'], (207.01, yp + 12.7), (207.01, yp + 13.97), (200.66, yp + 13.97))
gnd(200.66, yp + 13.97)
# MFB
u2b = OP('U2', 2, 266.7, 132.08, mirror='x')
ym = u2a['1'][1]
r30 = R('R30', '2k', 238.76, ym, h=True, fields=R_2K)
S.wire((xr, ym), r30['1'])
xm = 246.38
S.wire(r30['2'], (xm, ym))
c7 = C('C7', '4n7 C0G', xm, ym + 7.62, fields=C_4N7)
S.wire((xm, ym), c7['1']); S.wire(c7['2'], (xm, ym + 13.97)); gnd(xm, ym + 13.97)
yin = u2b['6'][1]
r32 = R('R32', '2k', 252.73, yin, h=True, fields=R_2K)
S.wire((xm, ym), (xm, yin)) if yin != ym else None
S.wire((xm, yin), r32['1']); S.wire(r32['2'], u2b['6'])
xi, xo2 = 257.81, 279.4
yo = u2b['7'][1]
c8 = C('C8', '470p C0G', 266.7, 121.92, h=True, fields=C_470P)
S.wire((xi, yin), (xi, 121.92), c8['1']); S.wire(c8['2'], (xo2, 121.92))
r31 = R('R31', '2k', 262.89, 111.76, h=True, fields=R_2K)
S.wire((xm, ym), (xm, 111.76), r31['1']); S.wire(r31['2'], (xo2, 111.76), (xo2, 121.92), (xo2, yo))
S.wire(u2b['7'], (xo2, yo))
S.wire(u2b['5'], (254.0, u2b['5'][1]), (254.0, u2b['5'][1] + 5.08)); gnd(254.0, u2b['5'][1] + 5.08)
T('Out = (IN+) − (IN−) × range gain, in phase with IN+.', 200, 158, 1.2)
T('R26–R29 0.1 % matched set; C5/C6 C0G from one reel.', 200, 161, 1.2)
T('Response: −0.09 dB at 20 kHz, −2.5 dB at 50 kHz, −65.5 dB at 450 kHz (calibrate).', 200, 164, 1.2)

# ================================================================ 04 OUTPUT
T('04   Output', 285, 112, 2.0, True)
r33 = R('R33', '100R', 287.02, yo, h=True, fields=mf('RR1220P-101-D', 'Susumu', '0.5%', 'Isolates cable C (OPA1656 drives 100 pF max)'))
S.wire((xo2, yo), r33['1'])
j4 = S.place('BTL_Interface:RCA_Jack', 'J4', 'OUT', 304.8, yo, 0, mirror='y',
             fp='BTL_Interface:Jack_RCA_SameSky_RCJ-01x_Horizontal',
             datasheet='https://www.sameskydevices.com/product/resource/rcj-01.pdf',
             fields=mf('RCJ-012', 'Same Sky', note='RCA right angle. To UCA222 line in / Notch input. Pin 1 sleeve, pin 2 tip.'),
             ref_at=(306, yo - 9), val_at=(306, yo - 6.8))
S.wire(r33['2'], (j4['2'][0], r33['2'][1])) if r33['2'][1] == j4['2'][1] else S.wire(r33['2'], (296.0, yo), (296.0, j4['2'][1]), j4['2'])
S.wire(j4['1'], (j4['1'][0], j4['1'][1] + 6.35)); gnd(j4['1'][0], j4['1'][1] + 6.35)
j3 = S.place('Connector_Generic:Conn_01x01', 'J3', 'GND', 342.9, 116.84, 0, fp=FP_W1,
             fields=mf('TBD 4 mm socket', '', note='GREEN panel socket. To amplifier board ground, never a speaker terminal.'),
             ref_at=(345.5, 112), val_at=(345.5, 114.2))
S.wire(j3['1'], (332.74, 116.84), (332.74, 121.92)); gnd(332.74, 121.92)
T('Range guide (TPA3250PFFB, 24 V):', 300, 148, 1.4, True)
T('full power ≈ 13 Vrms → /16 ×1', 300, 152, 1.2)
T('1 W / 8 Ω = 2.83 Vrms → /4 ×1', 300, 155, 1.2)
T('idle noise (≤ 100 µV) → /1 ×10', 300, 158, 1.2)
T('Keep the UCA222 below 1.28 Vrms (clip): −3 to −10 dBFS.', 300, 161, 1.2)

# ================================================================ 05 POWER
T('05   Battery supply: 2 × PP3 ≈ ±8.6 V, ≈ 17 mA', 200, 172, 2.0, True)
yP, yG, yN = 190.5, 215.9, 241.3
bt1 = S.place('Device:Battery', 'BT1', '9V PP3', 210.82, 203.2, 0, fp=FP_W2,
              fields=mf('TBD PP3 snap', '', note='Snap lead to pads. Red = +.'), ref_at=(204, 201), val_at=(204, 203.2))
bt2 = S.place('Device:Battery', 'BT2', '9V PP3', 210.82, 228.6, 0, fp=FP_W2,
              fields=mf('TBD PP3 snap', '', note='Snap lead to pads. Red = +.'), ref_at=(204, 226.4), val_at=(204, 228.6))
S.wire(bt1['2'], (210.82, yG)); S.wire(bt2['1'], (210.82, yG))
s3a = S.place('Switch:SW_DPDT_x2', 'S3', 'POWER', 226.06, yP, 0, unit=1,
              fields=mf('TBD DPDT toggle', '', note='Both rails switched together'),
              ref_at=(222, yP - 6.5), val_at=(222, yP - 4.3))
s3b = S.place('Switch:SW_DPDT_x2', 'S3', 'POWER', 226.06, yN, 0, unit=2,
              fields=mf('TBD DPDT toggle', ''), ref_at=(222, yN - 6.5), val_at=(222, yN - 4.3))
S.wire(bt1['1'], (210.82, yP), s3a['2']); S.wire(bt2['2'], (210.82, yN), s3b['5'])
S.noconn(*s3a['3']); S.noconn(*s3b['6'])
D_FL = mf('1N4148W', 'onsemi', note='Reverse-polarity block (inventory)')
d1 = S.place('Diode:1N4148W', 'D1', '1N4148W', 240.03, s3a['1'][1], 180, fp='Diode_SMD:D_SOD-123',
             fields=D_FL, ref_at=(238.5, s3a['1'][1] - 4.5), val_at=(238.5, s3a['1'][1] - 2.3))
d2 = S.place('Diode:1N4148W', 'D2', '1N4148W', 240.03, s3b['4'][1], 0, fp='Diode_SMD:D_SOD-123',
             fields=D_FL, ref_at=(237, s3b['4'][1] + 2.3), val_at=(237, s3b['4'][1] + 4.5))
S.wire(s3a['1'], d1['2']); S.wire(s3b['4'], d2['1'])
yPr, yNr = s3a['1'][1], s3b['4'][1]
xs_rail = 345.44
# bulk + LED
c9 = S.place('Device:C_Polarized', 'C9', '22u / 50V', 251.46, yPr + 7.62, 0, fp=FP_EL, fields=EL,
             ref_at=(253.7, yPr + 6), val_at=(253.7, yPr + 8.2))
c10 = S.place('Device:C_Polarized', 'C10', '22u / 50V', 251.46, yNr - 7.62, 0, fp=FP_EL, fields=EL,
              ref_at=(253.7, yNr - 9), val_at=(253.7, yNr - 6.8))
S.wire(c9['1'], (251.46, yPr)); S.wire(c9['2'], (251.46, yG))
S.wire(c10['1'], (251.46, yG)); S.wire(c10['2'], (251.46, yNr))
r34 = R('R34', '4k7', 269.24, yPr + 5.08, fields=mf('TBD 4k7', '', '1%', 'LED ≈ 1.4 mA'))
d3 = S.place('Device:LED', 'D3', 'GREEN', 269.24, yPr + 15.24, 90, fp='LED_SMD:LED_0805_2012Metric',
             fields=mf('KP-2012LSGC', 'Kingbright', note='Power on (inventory: 1)'), ref_at=(281.0, yPr + 14), val_at=(281.0, yPr + 16.2))
S.wire(r34['1'], (269.24, yPr)); S.wire(r34['2'], d3['2']); S.wire(d3['1'], (269.24, yG))
tops = [d1['1'], (251.46, yPr), (269.24, yPr)]
gnds = [(210.82, yG), (251.46, yG), (269.24, yG)]
bots = [d2['2'], (251.46, yNr)]
for k, u in enumerate(['U1', 'U2']):
    xu = 287.02 + k * 25.4
    pu = S.place('Amplifier_Operational:OPA1656ID', u, 'OPA1656ID', xu + 2.54, yG, 0, unit=3, fp=FP_OP,
                 fields=mf('OPA1656IDR', 'Texas Instruments'), ref_at=(xu + 1.5, yG - 1), val_at=(xu + 1.5, yG + 1.2), hide_val=True)
    ca = C(f'C{11 + 2 * k}', '100n', xu + 10.16, yPr + 7.62, fields=C_100N, fp=FP_C16)
    cb = C(f'C{12 + 2 * k}', '100n', xu + 10.16, yNr - 7.62, fields=C_100N, fp=FP_C16)
    S.wire(pu['8'], (pu['8'][0], yPr)); S.wire(pu['4'], (pu['4'][0], yNr))
    S.wire(ca['1'], (xu + 10.16, yPr)); S.wire(ca['2'], (xu + 10.16, yG))
    S.wire(cb['1'], (xu + 10.16, yG)); S.wire(cb['2'], (xu + 10.16, yNr))
    tops += [(pu['8'][0], yPr), (xu + 10.16, yPr)]
    gnds.append((xu + 10.16, yG)); bots += [(pu['4'][0], yNr), (xu + 10.16, yNr)]
    T(f'C{11 + 2 * k} C{12 + 2 * k} at {u} pins 8 / 4', xu - 3, yPr - 6, 1.1)
S.wire(*sorted(set(tops + [(xs_rail, yPr), (xs_rail - 12.7, yPr)])))
S.wire(*sorted(set(gnds + [(xs_rail, yG), (xs_rail - 12.7, yG)])))
S.wire(*sorted(set(bots + [(xs_rail, yNr), (xs_rail - 12.7, yNr)])))
S.power('+9V', xs_rail, yPr); S.power('-9V', xs_rail, yNr, 180); gnd(xs_rail, yG)
S.flag(xs_rail - 12.7, yPr)
S.flag(xs_rail - 12.7, yG)
S.wire((xs_rail - 12.7, yNr), (xs_rail - 12.7, yNr + 5.08)); S.flag(xs_rail - 12.7, yNr + 5.08)
T('D1/D2: a reversed snap cannot drive the rails backwards (0.7 V drop accepted).', 15, 246, 1.2)
T('Rails named +9V/−9V for ERC; actual ≈ ±8.6 V new, ≈ ±6.5 V at end of battery life (still enough headroom).', 15, 249, 1.2)
T('Switch S3 on BEFORE connecting a powered amplifier.', 15, 252, 1.2)

# mounting holes
for k, (x, y) in enumerate([(365.76, 30.48), (381.0, 30.48), (396.24, 30.48), (365.76, 43.18)], 1):
    S.place('Mechanical:MountingHole', f'H{k}', 'M3', x, y, 0, fp='MountingHole:MountingHole_3.2mm_M3',
            in_bom=False, ref_at=(x + 2.5, y - 1), val_at=(x + 2.5, y + 1.2))

S.write(OUT)
print('ok')
