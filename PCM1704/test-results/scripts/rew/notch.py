#!/usr/bin/env python3
"""Twin-T notch harmonic measurement: XU208 or PCM2706 -> DAC -> notch analyser -> UCA222 -> REW.

The notch removes the fundamental so the UCA222 only sees the residual. That lets harmonics be read
well below the UCA222's own distortion floor (about -95 dB). Run one DAC channel at a time, in two steps:

    python3 notch.py tune    <output-folder> --ch L      # analyser gain x1: find the null frequency
    python3 notch.py measure <output-folder> --ch L      # analyser gain high (x121): harmonics + calibration

Options:
    --ch L|R          DAC channel to play (default L)
    --in 1|2          UCA222 input the notch output is plugged into (default 1)
    --level DB        DAC test level in dBFS (default 0)
    --fmin/--fmax HZ  null search range for 'tune' (default 950-1150 Hz)
    --cal DB          calibration tone level in dBFS for 'measure' (default -50)
    --nmax N          highest harmonic (default 9)
    --yes             skip the 'set the gain, press Enter' prompts (the gain must already be set)
    --source S        xu208 (default, 24-bit) or pcm2706 (16-bit with 16-bit TPDF dither); see run_all.py
    --out-dev NAME    part of the source's device name, if auto-detection fails

How 'measure' gets real numbers: it plays a known-level tone (--cal) at each harmonic frequency through
the same analyser at the same gain, so the path gain G_n (twin-T attenuation plus amplifier gain, unknown
in advance) is measured directly. Each harmonic is then  H_n = reading_n - G_n - level  (dB re fundamental).
The analyser's own distortion is not removed: treat results near the floor, or about -120 dB with the
stripboard v1 notch (PET capacitors), as upper limits.

Needs REW at 48 kHz with its API server started. See ../README.md.
"""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rew import get, post, put, stop
from spec import spec, pk
import run_all as ra

CLIP_LIMIT = -3.0       # dBFS at the UCA222: above this the reading is not trusted


def confirm(msg):
    if '--yes' in sys.argv: print(msg.split('\nPress')[0] + '  [--yes: not waiting]', flush=True); return
    try: input(msg)
    except EOFError: sys.exit('\nNo keyboard input: set the gain, then re-run with --yes.')


def arg(name, default, cast=str):
    return cast(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def setup(ch, uca_in):
    ra.preflight(arg('--source', 'xu208'), arg('--out-dev', None))   # devices, 48 kHz, bit depth, dither, RTA
    post('audio/java/output-channel', {'channel': ch})
    post('audio/java/input-channel', {'channel': uca_in})


def play(level, freq, fft='64k', avg='4', settle=6):
    """Play a tone and return a fresh spectrum."""
    ra.rta(fft, avg)
    post('generator/level', {'value': level, 'unit': 'dBFS'})
    post('generator/frequency', {'value': round(freq, 2), 'unit': 'Hz'})
    post('generator/command', {'command': 'Play'})
    post('rta/command', {'command': 'Start'})
    time.sleep(1.5); post('rta/command', {'command': 'Reset averaging'})
    time.sleep(settle)
    return spec()


def at(s, f, w=3):
    return pk(s, f, w)[1]


def local_floor(s, f, w=60, gap=6):
    """Median of the bins around f, excluding the peak itself."""
    f0, df, m = s
    i = int(round((f - f0) / df))
    seg = sorted(m[max(0, i - w):max(0, i - gap)] + m[i + gap:i + w])
    return seg[len(seg) // 2] if seg else float('nan')


def golden(fn, a, b, tol=0.05):
    """Minimise fn on [a, b] (fn is noisy-ish but unimodal near a twin-T null)."""
    g = (math.sqrt(5) - 1) / 2
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = fn(c), fn(d)
    while b - a > tol:
        if fc < fd: b, d, fd = d, c, fc; c = b - g * (b - a); fc = fn(c)
        else:       a, c, fc = c, d, fd; d = a + g * (b - a); fd = fn(d)
    return (c, fc) if fc < fd else (d, fd)


def twin_t_db(ratio):
    """Ideal passive twin-T (Q = 0.25) attenuation at f/f0 = ratio, in dB."""
    x = ratio
    return 20 * math.log10(abs(1 - x * x) / math.hypot(1 - x * x, 4 * x))


def state_path(outdir, ch):
    return os.path.join(outdir, f'notch_{ch}.json')


def tune(outdir, ch, uca_in, level):
    fmin, fmax = arg('--fmin', 950.0, float), arg('--fmax', 1150.0, float)
    confirm(f'\nSet the notch analyser to gain x1 (JP1 and JP2 open). DAC {ch} -> notch input, notch output -> UCA222 input {uca_in}.'
          '\nPress Enter to start (the tone starts at the test level)... ')
    setup(ch, uca_in)
    # Coarse sweep, 4 Hz steps, short FFT.
    best = (None, 1e9); f = fmin
    print(f'Coarse sweep {fmin:.0f}-{fmax:.0f} Hz at {level} dBFS:', flush=True)
    while f <= fmax:
        r = at(play(level, f, '32k', '2', 3), f)
        if r > CLIP_LIMIT:
            stop(); sys.exit(f'Residual {r:.1f} dBFS at {f:.1f} Hz is near clipping: is the analyser really at x1?')
        print(f'  {f:7.1f} Hz  residual {r:7.1f} dBFS', flush=True)
        if r < best[1]: best = (f, r)
        f += 4.0
    if best[0] in (fmin, fmax) or best[0] is None:
        stop(); sys.exit(f'Null not inside {fmin}-{fmax} Hz (best {best}). Widen --fmin/--fmax.')
    # Fine search, 0.05 Hz.
    fn = lambda x: at(play(level, x, '64k', '2', 4), x)
    fnull, rnull = golden(fn, best[0] - 4, best[0] + 4)
    # Pass-band reference at about 10 x f_null (ideal twin-T there: about -0.7 dB), 20 dB down to be safe.
    fref = 10 * fnull
    gpass = at(play(level - 20, fref, '64k', '4', 6), fref) - (level - 20) - twin_t_db(fref / fnull)
    stop()
    depth = (rnull - level) - gpass
    st = dict(ch=ch, uca_in=uca_in, level=level, f_null=round(fnull, 2), residual_x1_dbfs=round(rnull, 1),
              passband_gain_x1_db=round(gpass, 2), null_depth_db=round(depth, 1), tuned=time.strftime('%Y-%m-%d %H:%M'))
    json.dump(st, open(state_path(outdir, ch), 'w'), indent=1)
    print(f'\nNull at {fnull:.2f} Hz, depth about {depth:.1f} dB (residual {rnull:.1f} dBFS at x1).', flush=True)
    hi = rnull + 41.7
    print(f'At x121 the residual would be about {hi:.1f} dBFS' +
          (' -- too close to clipping: improve the null or use x11.' if hi > -6 else ' -- fine.'))
    print(f'Next: the tone is stopped. Fit JP1+JP2 for x121, then run:  python3 notch.py measure {outdir} --ch {ch}')


def measure(outdir, ch, uca_in, level):
    p = state_path(outdir, ch)
    if not os.path.exists(p): sys.exit(f'No {p}. Run "notch.py tune {outdir} --ch {ch}" first.')
    st = json.load(open(p))
    cal, nmax = arg('--cal', -50.0, float), arg('--nmax', 9, int)
    confirm(f'\nSet the analyser to its high gain (x121: JP1 and JP2 fitted). The tone is stopped.\nPress Enter to continue... ')
    setup(ch, uca_in)
    # Re-touch the null at high gain (more sensitive), +/-0.6 Hz.
    fn = lambda x: at(play(level, x, '64k', '2', 4), x)
    r0 = fn(st['f_null'])
    if r0 > CLIP_LIMIT:
        stop(); sys.exit(f'Residual {r0:.1f} dBFS at x121 is near clipping. Re-run tune, or use x11.')
    fnull, rnull = golden(fn, st['f_null'] - 0.6, st['f_null'] + 0.6, 0.03)
    print(f'Null re-touched: {fnull:.2f} Hz, residual {rnull:.1f} dBFS', flush=True)
    # Main measurement: long FFT, more averages.
    s = play(level, fnull, '128k', '16', 30)
    stop()
    raw = {n: (at(s, n * fnull), local_floor(s, n * fnull)) for n in range(2, nmax + 1)}
    spurs = {m: at(s, 1000 * m) for m in range(1, nmax + 1)}
    # Calibration at each harmonic frequency.
    gains = {}
    for n in range(2, nmax + 1):
        lv = cal
        while True:
            r = at(play(lv, n * fnull, '64k', '4', 6), n * fnull)
            if r < CLIP_LIMIT - 3 or lv < cal - 30: break
            lv -= 10
        gains[n] = r - lv
        print(f'  cal H{n} ({n * fnull:7.1f} Hz): path gain {gains[n]:6.1f} dB '
              f'(ideal twin-T {twin_t_db(n):5.1f} dB + amplifier)', flush=True)
    stop()
    rows, power = [], 0.0
    for n in range(2, nmax + 1):
        rd, fl = raw[n]
        h = rd - gains[n] - level
        floor_re = fl - gains[n] - level
        clear = rd - fl
        limited = clear < 6
        if not limited: power += 10 ** (h / 10)
        rows.append(dict(n=n, freq=round(n * fnull, 1), reading_dbfs=round(rd, 1), path_gain_db=round(gains[n], 1),
                         harmonic_db=round(h, 1), floor_db=round(floor_re, 1), above_floor_db=round(clear, 1),
                         floor_limited=limited))
    thd = round(10 * math.log10(power), 1) if power > 0 else None
    st.update(source=ra.SRC['label'], measured=time.strftime('%Y-%m-%d %H:%M'), f_null_hi=round(fnull, 2), residual_hi_dbfs=round(rnull, 1),
              cal_level=cal, harmonics=rows, thd_db=thd, spurs_1k_dbfs={k: round(v, 1) for k, v in spurs.items()})
    json.dump(st, open(p, 'w'), indent=1)
    write_summary(outdir)
    print(f'\nTHD (harmonics clear of the floor only): {thd} dB re fundamental. Written: {os.path.join(outdir, "notch_summary.md")}')


def write_summary(outdir):
    L = ['# Twin-T notch harmonic measurement', '',
         'Harmonic levels are in dB relative to the fundamental at the DAC output. Each path gain was measured with a',
         'calibration tone at that frequency, so twin-T attenuation and amplifier gain are both corrected.',
         'The analyser\'s own distortion is not removed. "Floor-limited" readings are upper limits.', '']
    for ch in ('L', 'R'):
        p = state_path(outdir, ch)
        if not os.path.exists(p): continue
        st = json.load(open(p))
        L += [f"## Channel {ch} ({st.get('measured', 'not measured yet')})", '',
              f"Source: {st.get('source', 'XU208, 24-bit')}. Test level {st['level']} dBFS. Null {st.get('f_null_hi', st['f_null'])} Hz, depth about {st['null_depth_db']} dB at x1.", '']
        if 'harmonics' in st:
            L += ['| H | Frequency | Level (dB re fund.) | Analyser floor | Above floor | Note |', '|---|---|---|---|---|---|']
            for r in st['harmonics']:
                L.append(f"| {r['n']} | {r['freq']} Hz | {'≤ ' if r['floor_limited'] else ''}{r['harmonic_db']} dB | {r['floor_db']} dB "
                         f"| {r['above_floor_db']} dB | {'floor-limited' if r['floor_limited'] else ''} |")
            L += ['', f"**THD (H2–H{st['harmonics'][-1]['n']}, clear harmonics only): {st['thd_db']} dB.**", '',
                  f"Bench spurs at 1 kHz multiples (dBFS at the UCA222, not part of THD): {st['spurs_1k_dbfs']}", '']
    open(os.path.join(outdir, 'notch_summary.md'), 'w').write('\n'.join(L))


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('tune', 'measure'): sys.exit(__doc__)
    outdir = os.path.abspath(sys.argv[2]); os.makedirs(outdir, exist_ok=True)
    ch, uca_in, level = arg('--ch', 'L'), arg('--in', 1, int), arg('--level', 0.0, float)
    if ch not in ('L', 'R'): sys.exit('--ch must be L or R')
    try:
        get('audio/status')
    except OSError:
        sys.exit('REW API not reachable on localhost:4735. Start it in REW: Preferences -> API -> Start server.')
    try:
        (tune if sys.argv[1] == 'tune' else measure)(outdir, ch, uca_in, level)
    finally:
        stop()


if __name__ == '__main__':
    main()
