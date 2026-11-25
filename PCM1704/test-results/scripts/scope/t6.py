import sys, struct, math, time, subprocess, json; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope2 import block, text, q
def snap():
    block(':DATA:WAVE:SCREEN:HEAD?')
    out = {}
    for ch in ('CH1', 'CH2'):
        d = block(':DATA:WAVE:SCREEN:%s?' % ch)[0]
        out[ch] = list(struct.unpack('<%dh' % (len(d) // 2), d))
    return out
def setv(c, v):
    q(c + ' ' + v); time.sleep(0.3); got = text(c + '?'); return got
def dc(vpd1, vpd2, n=5):
    m1 = m2 = 0
    for _ in range(n):
        s = snap(); m1 += sum(s['CH1']) / len(s['CH1']); m2 += sum(s['CH2']) / len(s['CH2']); time.sleep(0.3)
    return m1 / n / 400 * vpd1, m2 / n / 400 * vpd2
def noise(vpd, n=5, W=12):
    rs = []; alt = []
    for _ in range(n):
        v = snap()['CH1']; m = sum(v) / len(v)
        f = [sum(v[i:i + W]) / W for i in range(len(v) - W)]; mf = sum(f) / len(f)
        rs.append(math.sqrt(sum((x - mf) ** 2 for x in f) / len(f)) / 400 * vpd)
        alt.append(abs(sum(x * (-1) ** i for i, x in enumerate(v)) / len(v)) / 400 * vpd)
        time.sleep(0.3)
    return sum(rs) / n, sum(alt) / n
mode = sys.argv[1]
q(':ACQ:MODE SAMPle'); setv(':HOR:SCAL', '200us'); q(':HOR:OFFS 0'); q(':CH1:OFFS 0'); q(':CH2:OFFS 0')
if mode in ('dc', 'all'):
    q(':CH1:COUP DC'); q(':CH2:COUP DC')
    print('CH1 scale', setv(':CH1:SCAL', '200mV'), ' CH2 scale (pre-probe)', setv(':CH2:SCAL', '20.0mV'))
    time.sleep(1); a, b = dc(0.2, 0.2)
    print('coarse DC: CH1 %+.1f mV  CH2 %+.1f mV' % (a * 1e3, b * 1e3))
    if abs(a) < 0.06:
        print('CH1 scale', setv(':CH1:SCAL', '20.0mV')); time.sleep(1); a, _ = dc(0.02, 0.2)
        print('fine DC: CH1 %+.2f mV' % (a * 1e3))
    print('meas AVER:', text(':MEAS:CH1:AVER?'), '|', text(':MEAS:CH2:AVER?'))
if mode in ('noise', 'all'):
    q(':CH1:COUP AC'); print('CH1 scale', setv(':CH1:SCAL', '20.0mV')); time.sleep(1)
    r, alt = noise(0.02)
    print('CH1 noise, filtered to ~40 kHz: %.3f mV rms (scope interleave pattern %.2f mV peak, removed)' % (r * 1e3, alt * 1e3))
    print('meas PKPK:', text(':MEAS:CH1:PKPK?'))
