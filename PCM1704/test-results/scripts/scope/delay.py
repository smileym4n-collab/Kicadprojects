"""Inter-channel delay at 10 kHz (CH2 lead over CH1, us). Usage: delay.py [label]"""
import sys, time, math, struct, subprocess, json; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope2 import q, block
f, dt = 10000, 20e-6 / 100
q(':HOR:SCAL 20us'); q(':CH1:SCAL 50.0mV'); q(':CH2:SCAL 50.0mV'); time.sleep(0.3)
p = subprocess.Popen(['afplay', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'test-signals', 'T5_10000Hz_-6dBFS.wav')]); time.sleep(3)
out = []
for k in range(3):
    block(':DATA:WAVE:SCREEN:HEAD?'); ph = {}; amp = {}
    for c in ('CH1', 'CH2'):
        d = block(':DATA:WAVE:SCREEN:%s?' % c)[0]; x = struct.unpack('<%dh' % (len(d)//2), d); n = len(x); m = sum(x)/n
        a = sum((v-m)*math.sin(2*math.pi*f*i*dt) for i, v in enumerate(x)); b = sum((v-m)*math.cos(2*math.pi*f*i*dt) for i, v in enumerate(x))
        ph[c] = math.atan2(b, a); amp[c] = math.hypot(a, b) * 2 / n / 400 * 0.5 / math.sqrt(2)
    d = (ph['CH2'] - ph['CH1'] + math.pi) % (2*math.pi) - math.pi
    out.append(d / (2*math.pi*f) * 1e6); time.sleep(0.3)
p.terminate(); p.wait()
print(f"{sys.argv[1] if len(sys.argv) > 1 else ''}: CH2 leads CH1 by {sum(out)/3:+.2f} us (one sample at 44.1 kHz = 22.68 us); levels CH1 {amp['CH1']:.3f} CH2 {amp['CH2']:.3f} Vrms")
