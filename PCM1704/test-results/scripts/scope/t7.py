# usage: t7.py <wav or 'none'> <frames> <label>
import sys, struct, math, cmath, time, subprocess, json; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope2 import q, block, text
SIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'test-signals') + '/'
wav, N, label = sys.argv[1], int(sys.argv[2]), sys.argv[3]
q(':ACQ:MODE SAMPle'); q(':HOR:SCAL 200us'); q(':HOR:OFFS 0')
q(':CH1:COUP AC'); q(':CH1:SCAL 20.0mV'); q(':CH1:OFFS 0')
q(':CH2:COUP DC'); q(':CH2:SCAL 100mV'); q(':CH2:OFFS 0')
q(':TRIG:SING:EDGE:SOUR CH2'); q(':TRIG:SING:EDGE:SLOP RISE'); q(':TRIG:SING:EDGE:LEV 0')
p = subprocess.Popen(['afplay', SIG + wav]) if wav != 'none' else None
time.sleep(3)
dt, f = 2e-6, 1000.0
def cfit(v):
    n = len(v); m = sum(v) / n
    S = [math.sin(2 * math.pi * f * i * dt) for i in range(n)]; C = [math.cos(2 * math.pi * f * i * dt) for i in range(n)]
    ss = sum(s * s for s in S); cc = sum(c * c for c in C); sc = sum(s * c for s, c in zip(S, C))
    bs = sum((x - m) * s for x, s in zip(v, S)); bc = sum((x - m) * c for x, c in zip(v, C))
    det = ss * cc - sc * sc
    a = (bs * cc - bc * sc) / det; b = (bc * ss - bs * sc) / det
    return complex(a, b)
ratios = []; a2s = []
for k in range(N * 2):
    if len(ratios) >= N: break
    if p and p.poll() is not None:
        p = subprocess.Popen(['afplay', SIG + wav]); time.sleep(2)
    block(':DATA:WAVE:SCREEN:HEAD?')
    v = {}
    for ch in ('CH1', 'CH2'):
        d = block(':DATA:WAVE:SCREEN:%s?' % ch)[0]; v[ch] = struct.unpack('<%dh' % (len(d) // 2), d)
    a1 = cfit(v['CH1']) / 400 * 0.020   # volts peak (complex)
    a2 = cfit(v['CH2']) / 400 * 1.0
    if wav != 'none' and abs(a2) < 2.5:
        continue  # drive not present in this frame
    a2s.append(abs(a2))
    if max(v['CH1']) > 1500 or min(v['CH1']) < -1500:
        print('CH1 is clipping: the driven channel is on CH1, play the other file'); break
    ratios.append(a1 / a2)
    time.sleep(0.25)
if p: p.terminate()
if ratios:
    n = len(ratios); R = sum(ratios) / n
    mags = [abs(r) for r in ratios]
    sd = math.sqrt(sum(abs(r - R) ** 2 for r in ratios) / max(n - 1, 1)) / math.sqrt(n)
    A2 = sum(a2s) / len(a2s)
    print('%s: driven CH2 %.3f Vrms; CH1 1 kHz component %.2f uV rms' % (label, A2 / math.sqrt(2), abs(R) * A2 / math.sqrt(2) * 1e6))
    print('  crosstalk (vector average of %d frames): %.1f dB, uncertainty floor %.1f dB' % (n, 20 * math.log10(max(abs(R), 1e-12)), 20 * math.log10(max(sd, 1e-12))))
    print('  scalar average |ratio|: %.1f dB' % (20 * math.log10(sum(mags) / n)))
    json.dump({'label': label, 'R': [R.real, R.imag], 'sd': sd, 'A2': A2}, open('t7_%s.json' % label, 'w'))
