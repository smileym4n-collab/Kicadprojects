"""Ad-hoc DOS1102 capture: cap.py <wav|none> <ch1_scal> <ch2_scal> <hscale> [label]  (scales pre-probe, scope spelling)"""
import sys, os, math, struct, time, subprocess, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope2 import q, block, text
SIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'test-signals') + '/'
PROBE = [float(x) for x in os.environ.get('PROBE', '10,10').split(',')]
VAL = {'20.0mV': .02, '50.0mV': .05, '100mV': .1, '200mV': .2, '500mV': .5, '1.00V': 1, '2.00V': 2, '5.00V': 5}
HS = {'10ms': 10e-3, '2.0ms': 2e-3, '1.0ms': 1e-3, '500us': 500e-6, '200us': 200e-6, '20us': 20e-6, '10us': 10e-6}
wav, s1, s2, hs = sys.argv[1:5]; label = sys.argv[5] if len(sys.argv) > 5 else 'cap'
q(':ACQ:MODE SAMPle'); q(':HOR:OFFS 0'); q(':CH1:COUP DC'); q(':CH2:COUP DC'); q(':CH1:OFFS 0'); q(':CH2:OFFS 0')
q(':CH1:SCAL ' + s1); q(':CH2:SCAL ' + s2); q(':HOR:SCAL ' + hs); time.sleep(0.4)
g1, g2, gh = text(':CH1:SCAL?'), text(':CH2:SCAL?'), text(':HOR:SCAL?')
p = subprocess.Popen(['afplay', SIG + wav]) if wav != 'none' else None
time.sleep(float(os.environ.get("SETTLE", "3")))
block(':DATA:WAVE:SCREEN:HEAD?')
v = {c: struct.unpack('<%dh' % (len(d) // 2), d) for c in ('CH1', 'CH2') for d in [block(':DATA:WAVE:SCREEN:%s?' % c)[0]]}
bmp = q(':DATA:WAVE:SCREEN:BMP?'); open(label + '.bmp', 'wb').write(bmp[4:])
if p: p.terminate(); p.wait()
dt = HS[gh] / 100
def fit(x, f0=float(os.environ.get('F0', '1000'))):
    W = 12; x = [sum(x[i:i + W]) / W for i in range(len(x) - W)]   # remove interleave pattern
    best = None
    for k in range(-30, 31):
        f = f0 * (1 + k * 0.0005); n = len(x)
        S = [math.sin(2 * math.pi * f * i * dt) for i in range(n)]; C = [math.cos(2 * math.pi * f * i * dt) for i in range(n)]
        m = sum(x) / n; ss = sum(s * s for s in S); cc = sum(c * c for c in C); sc = sum(s * c for s, c in zip(S, C))
        bs = sum((a - m) * s for a, s in zip(x, S)); bc = sum((a - m) * c for a, c in zip(x, C)); det = ss * cc - sc * sc
        a = (bs * cc - bc * sc) / det; b = (bc * ss - bs * sc) / det
        res = sum((xx - m - a * s - b * c) ** 2 for xx, s, c in zip(x, S, C))
        if best is None or res < best[0]: best = (res, f, math.hypot(a, b), m)
    return best
out = {'wav': wav, 'scal': [g1, g2], 'hscale': gh}
for (c, g), pr in zip((('CH1', g1), ('CH2', g2)), PROBE):
    x = v[c]; vpd = VAL[g] * pr; res, f, amp, m = fit(x)
    out[c] = dict(f=round(f, 1), vrms_pre=amp / 400 * vpd / math.sqrt(2), dc_pre=m / 400 * vpd, clip=max(x) > 1900 or min(x) < -1900, range=[min(x), max(x)])
    print(f"{c} ({g}/div pre-probe, x{pr:g}): {out[c]['vrms_pre']:9.4f} Vrms at {f:.1f} Hz, DC {out[c]['dc_pre']*1e3:+.0f} mV, counts {min(x)}..{max(x)}{' CLIP' if out[c]['clip'] else ''}")
json.dump(out, open(label + '.json', 'w'), indent=1)
