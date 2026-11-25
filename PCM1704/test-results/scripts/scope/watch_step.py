import sys, struct, time; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope2 import q, block, text
q(':HOR:SCAL 500ms'); time.sleep(0.3); print('timebase', text(':HOR:SCAL?'), flush=True); q(':HOR:OFFS 0')
t0 = time.time(); found = None
while time.time() - t0 < 600:
    block(':DATA:WAVE:SCREEN:HEAD?')
    d = block(':DATA:WAVE:SCREEN:CH1?')[0]; v = struct.unpack('<%dh' % (len(d) // 2), d)
    if max(v) - min(v) > 300:
        if found is None: found = time.time(); print('step seen at %.0f s' % (found - t0), flush=True)
    if found and time.time() - found > 3:
        r = q(':DATA:WAVE:SCREEN:BMP?'); open('t6_step.bmp', 'wb').write(r[4:])
        print('captured; CH1 range %d..%d counts' % (min(v), max(v)), flush=True); break
    time.sleep(1)
else:
    print('timed out', flush=True)
