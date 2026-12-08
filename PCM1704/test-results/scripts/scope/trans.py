"""Power-on/off transient capture on the DOS1102.
  trans.py arm <hscale> <ch1_scal> <ch2_scal> <trig_src CH1|CH2> <RISE|FALL> <level>   (scales pre-probe, scope spelling)
  trans.py grab <label>        -> label.bmp, label.json (peak/min/final in volts, probe factors from PROBE env)
Press SINGLE on the scope after 'arm', then switch the supply, then run 'grab'."""
import sys, os, struct, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope2 import q, block, text
PROBE = [float(x) for x in os.environ.get('PROBE', '1,10').split(',')]
VAL = {'20.0mV': .02, '50.0mV': .05, '100mV': .1, '200mV': .2, '500mV': .5, '1.00V': 1, '2.00V': 2, '5.00V': 5, '10.0V': 10}
if sys.argv[1] == 'arm':
    hs, s1, s2, src, slope, lev = sys.argv[2:8]
    q(':ACQ:MODE SAMPle'); q(':CH1:COUP DC'); q(':CH2:COUP DC'); q(':CH1:OFFS 0'); q(':CH2:OFFS 0')
    q(':CH1:SCAL ' + s1); q(':CH2:SCAL ' + s2); q(':HOR:SCAL ' + hs); q(':HOR:OFFS 0')
    q(':TRIG:SING:EDGE:SOUR ' + src); q(':TRIG:SING:EDGE:SLOP ' + slope); q(':TRIG:SING:EDGE:COUP DC'); q(':TRIG:SING:EDGE:LEV ' + lev)
    time.sleep(0.4)
    for c in (':CH1:SCAL?', ':CH2:SCAL?', ':HOR:SCAL?', ':TRIG:SING:EDGE:SOUR?', ':TRIG:SING:EDGE:SLOP?', ':TRIG:SING:EDGE:LEV?'):
        print(c, text(c))
else:
    label = sys.argv[2]
    g1, g2, gh = text(':CH1:SCAL?'), text(':CH2:SCAL?'), text(':HOR:SCAL?')
    block(':DATA:WAVE:SCREEN:HEAD?')
    out = {'scal': [g1, g2], 'hscale': gh, 'probe': PROBE}
    for (c, g), pr in zip((('CH1', g1), ('CH2', g2)), PROBE):
        d = block(':DATA:WAVE:SCREEN:%s?' % c)[0]; x = struct.unpack('<%dh' % (len(d) // 2), d)
        k = VAL[g] * pr / 400
        out[c] = dict(max_V=round(max(x) * k, 4), min_V=round(min(x) * k, 4), first_V=round(sum(x[:20]) / 20 * k, 4),
                      last_V=round(sum(x[-20:]) / 20 * k, 4), clip=max(x) > 1900 or min(x) < -1900)
        print(c, g, 'x%g' % pr, out[c])
    bmp = q(':DATA:WAVE:SCREEN:BMP?'); open(label + '.bmp', 'wb').write(bmp[4:])
    os.system(f'sips -s format png {label}.bmp --out {label}.png >/dev/null 2>&1')
    json.dump(out, open(label + '.json', 'w'), indent=1)
