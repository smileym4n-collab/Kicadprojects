import sys, struct, math, time, subprocess, json; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope2 import block, text, q
SIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'test-signals') + '/'
plan = [(20, '10ms', 0.01e-3*10), (100, '2.0ms', 0), (1000, '200us', 0), (10000, '20us', 0), (20000, '10us', 0)]
SCALE_S = {'10ms': 10e-3, '2.0ms': 2e-3, '200us': 200e-6, '20us': 20e-6, '10us': 10e-6}

def get(ch):
    d = block(':DATA:WAVE:SCREEN:%s?' % ch)[0]
    return list(struct.unpack('<%dh' % (len(d) // 2), d))

def solve3(A, b):
    # Gaussian elimination for 3x3
    M = [A[i][:] + [b[i]] for i in range(3)]
    for i in range(3):
        p = max(range(i, 3), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        for r in range(3):
            if r != i:
                k = M[r][i] / M[i][i]
                M[r] = [x - k * y for x, y in zip(M[r], M[i])]
    return [M[i][3] / M[i][i] for i in range(3)]

def fit(v, dt, f0):
    best = None
    for k in range(-60, 61):
        f = f0 * (1 + k * 0.0005)
        S = [math.sin(2 * math.pi * f * i * dt) for i in range(len(v))]
        C = [math.cos(2 * math.pi * f * i * dt) for i in range(len(v))]
        cols = [[1.0] * len(v), S, C]
        A = [[sum(a * b for a, b in zip(cols[r], cols[c])) for c in range(3)] for r in range(3)]
        b = [sum(a * x for a, x in zip(cols[r], v)) for r in range(3)]
        m, s, c = solve3(A, b)
        res = sum((x - m - s * S[i] - c * C[i]) ** 2 for i, x in enumerate(v))
        if best is None or res < best[0]:
            best = (res, f, math.hypot(s, c), m)
    res, f, a, m = best
    return f, a, math.sqrt(res / len(v))

q(':ACQ:MODE SAMPle'); q(':HOR:OFFS 0')
q(':CH1:SCAL 500mV'); q(':CH2:SCAL 50mV'); q(':CH1:OFFS 0'); q(':CH2:OFFS 0')
q(':CH1:COUP DC'); q(':CH2:COUP DC')
q(':TRIG:SING:EDGE:SOUR CH2'); q(':TRIG:SING:EDGE:LEV 0')
out = {}; prev = None
sel = [int(x) for x in sys.argv[1:]] or [f for f, _, _ in plan]
rows = []
for f0 in sel:
    sc = {f: s for f, s, _ in plan}[f0]
    q(':HOR:SCAL ' + sc); time.sleep(0.3)
    got = text(':HOR:SCAL?')
    assert got == sc, (sc, got)
    p = subprocess.Popen(['afplay', SIG + 'T5_%dHz_-6dBFS.wav' % f0])
    time.sleep(5 if f0 == 20 else 3)
    block(':DATA:WAVE:SCREEN:HEAD?')  # latches a fresh snapshot
    v1, v2 = get('CH1'), get('CH2')
    stale = prev is not None and v1 == prev
    prev = v1
    bmp = q(':DATA:WAVE:SCREEN:BMP?'); open('t5_%d.bmp' % f0, 'wb').write(bmp[4:])
    p.terminate(); p.wait(); time.sleep(0.5)
    dt = SCALE_S[sc] / 100  # 1520 points over 15.2 div
    r = {}
    for name, v, vpd in (('CH1', v1, 0.5), ('CH2', v2, 0.5)):
        f, a, rr = fit(v, dt, f0)
        vrms = a / 400 * vpd / math.sqrt(2)
        r[name] = (f, vrms, rr / 400 * vpd)
    out[f0] = r; rows.append((f0, r))
    print('%5d Hz  CH1 %.4f Vrms (fit f %.1f)  CH2 %.4f Vrms (fit f %.1f)%s' % (f0, r['CH1'][1], r['CH1'][0], r['CH2'][1], r['CH2'][0], '  STALE FRAME' if stale else ''), flush=True)
json.dump(rows, open('t5_%s.json' % '_'.join(sys.argv[1:] or ['all']), 'w'))
