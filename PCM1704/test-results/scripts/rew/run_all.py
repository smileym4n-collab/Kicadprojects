#!/usr/bin/env python3
"""PCM1704 DAC bench run: XU208 (24-bit) -> DAC -> attenuator leads -> UCA222 -> REW.

Usage:
    python3 run_all.py <output-folder> [--only map,level,thd,lin,rates,spurs,spectrum]

Needs REW running with its API server started (Preferences -> API -> Start server).
Writes results.json, summary.md and spectrum PNGs into <output-folder>.
See ../README.md for the hardware set-up.
"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rew import get, post, put, measure, stop
from spec import spec, pk, floor

OUT_DEV, IN_DEV = 'XMOS USB AUDIO ', 'USB Audio CODEC'
F0 = 997                     # not 1 kHz: the bench has spurs at every 1 kHz multiple
ALL = ['map', 'level', 'thd', 'lin', 'rates', 'spurs', 'spectrum']
BUILD = os.path.join(HERE, 'build')


def tool(name):
    """Compile a Swift helper on first use."""
    exe = os.path.join(BUILD, name)
    src = os.path.join(HERE, name + '.swift')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        os.makedirs(BUILD, exist_ok=True)
        subprocess.run(['swiftc', '-O', src, '-o', exe], check=True, capture_output=True)
    return exe


def xmos_format():
    out = subprocess.run([tool('fmt')], capture_output=True, text=True).stdout
    return next((l for l in out.splitlines() if l.startswith('XMOS') and ' out ' in l), 'XMOS not found')


def set_rate_24(rate):
    r = subprocess.run([tool('set24'), str(rate)], capture_output=True, text=True).stdout.strip()
    if 'bits 24' not in r or f'rate {float(rate)}' not in r:
        sys.exit(f'Could not set the XU208 to 24-bit at {rate} Hz: {r}')
    return r


def one(d):
    return d[0] if isinstance(d, list) else d


def channel(ch):
    post('audio/java/output-channel', {'channel': ch})
    post('audio/java/input-channel', {'channel': 1 if ch == 'L' else 2})


def rta(fft='128k', avg='8'):
    put('rta/configuration', {'fftLength': fft, 'averaging': avg, 'window': 'Blackman-Harris 7',
                              'calcDistortionEnabled': True, 'fundamentalFromSineGen': True})


def preflight():
    if not isinstance(get('audio/status'), dict):
        sys.exit('REW API not reachable on localhost:4735. Start it in REW: Preferences -> API -> Start server.')
    outs, ins = get('audio/java/output-devices'), get('audio/java/input-devices')
    if OUT_DEV not in outs: sys.exit(f'XU208 not found. REW outputs: {outs}')
    if IN_DEV not in ins: sys.exit(f'UCA222 not found. REW inputs: {ins}')
    post('audio/java/output-device', {'device': OUT_DEV})
    post('audio/java/input-device', {'device': IN_DEV})
    sr = get('audio/samplerate')
    if not (isinstance(sr, dict) and sr.get('value') == 48000.0):
        sys.exit(f'Set REW to 48 kHz first (Preferences -> Soundcard). It reports {sr}.')
    set_rate_24(48000)
    post('generator/signal', {'signal': 'sine'})
    put('generator/signal/configuration', {'addDither': True, 'ditherBits': 24})
    put('rta/distortion-configuration', {'lowPass': 20000, 'highPass': 20, 'enableLowPass': True,
                                         'enableHighPass': True, 'distortionUnit': 'dB'})
    post('rta/y-axis', 'dBFS')
    rta()
    print('Pre-flight OK:', xmos_format(), flush=True)


def t_map(res):
    """Play each channel alone and read both UCA222 inputs."""
    rta('64k', '4'); out = {}
    for ch in ('L', 'R'):
        post('audio/java/output-channel', {'channel': ch}); row = {}
        for inp in (1, 2):
            post('audio/java/input-channel', {'channel': inp}); measure(-6, F0, 6)
            row[f'in{inp}'] = pk(spec(), F0, 3)[1]
        out[ch] = row
        print(f'  map: playing {ch} only -> UCA222 in1 {row["in1"]} dBFS, in2 {row["in2"]} dBFS', flush=True)
    stop(); rta(); res['map'] = out
    ok = out['L']['in1'] > out['L']['in2'] + 60 and out['R']['in2'] > out['R']['in1'] + 60
    if not ok: print('  WARNING: channel mapping is not L->in1, R->in2. Check the leads before trusting L/R labels.')


def t_level(res):
    """0 dBFS level at the UCA222; also guards against clipping."""
    out = {}
    for ch in ('L', 'R'):
        channel(ch); d = one(measure(0, F0, 12)[0])
        out[ch] = round(d['fundamentaldBFS'], 2)
        print(f'  level: {ch} 0 dBFS -> {out[ch]} dBFS at the UCA222 (keeper board: -5.13)', flush=True)
    stop(); res['level'] = out
    if max(out.values()) > -1.5:
        sys.exit('Level at the UCA222 is above -1.5 dBFS: are the attenuator leads fitted? Stopping to avoid clipping.')


def t_thd(res):
    out = []
    for ch in ('L', 'R'):
        channel(ch)
        for lvl in (0, -3, -6, -10, -20, -30):
            d = one(measure(lvl, F0, 18)[0]); s = spec(); f = pk(s, F0, 3)[1]
            r = dict(ch=ch, lvl=lvl, thd=round(d['thd']['value'], 1), thdn=round(d['thdPlusN']['value'], 1),
                     h2_5=[round(pk(s, F0 * n, 3)[1] - f, 1) for n in range(2, 6)])
            print('  thd:', r, flush=True); out.append(r)
        stop()
    res['thd'] = out


def t_lin(res):
    rta('128k', '16'); out = []
    for ch in ('L', 'R'):
        channel(ch); ref = None
        for lvl in (-20, -60, -70, -80, -90, -100, -110, -120):
            measure(lvl, F0, 28); s = spec(); f = pk(s, F0, 2)[1]
            if ref is None: ref = f - lvl
            r = dict(ch=ch, lvl=lvl, err=round(f - ref - lvl, 2), above_floor=round(f - floor(s, 1500), 1))
            print('  lin:', r, flush=True); out.append(r)
        stop()
    rta(); res['lin'] = out


def t_rates(res):
    channel('L'); out = []
    for rate in (44100, 96000, 88200, 48000, 96000, 44100, 48000):
        set_rate_24(rate); time.sleep(3)
        d = one(measure(0, F0, 16)[0]); fmt = xmos_format()
        r = dict(rate=rate, format_ok=(f'rate {float(rate)}' in fmt and 'bits 24' in fmt),
                 inFS=round(d['fundamentaldBFS'], 2), thd=round(d['thd']['value'], 1), thdn=round(d['thdPlusN']['value'], 1))
        print('  rates:', r, flush=True); out.append(r)
        post('generator/command', {'command': 'Stop'})
    stop(); set_rate_24(48000); res['rates'] = out


def t_spurs(res):
    channel('L'); measure(-20, F0, 22); s = spec(); stop()
    res['spurs'] = dict(at_1k_multiples=[pk(s, 1000 * n, 3)[1] for n in range(2, 8)], floor=floor(s, 2500))
    print('  spurs (2-7 kHz, dBFS at UCA222):', res['spurs'], flush=True)


def t_spectrum(res, outdir):
    off = res.get('level') or {}
    for ch in ('L', 'R'):
        channel(ch); d = one(measure(0, F0, 18)[0]); s = spec(); stop()
        f0, df, m = s; o = off.get(ch, round(d['fundamentaldBFS'], 2))
        fund = pk(s, F0, 3)[1]
        txt = os.path.join(outdir, f'spectrum_{ch}.txt')
        with open(txt, 'w') as fh:
            fh.write(f"{d['thd']['value']:.2f} {d['thdPlusN']['value']:.2f}\n")
            fh.write(' '.join(f'{pk(s, F0 * n, 3)[1] - fund:.2f}' for n in range(2, 10)) + '\n')
            for i, v in enumerate(m):
                fh.write(f'{f0 + i * df:.4f} {v - o:.3f}\n')
        name = 'left' if ch == 'L' else 'right'
        png = os.path.join(outdir, f'REW_997Hz_0dBFS_{name}_spectrum.png')
        subprocess.run([tool('plot'), txt, png, f'PCM1704 / DF1704 DAC — {name} channel, 997 Hz at 0 dBFS (2.0 Vrms)', str(F0),
                        'XU208 24-bit 48 kHz → DAC → Behringer UCA222, REW 128k FFT, Blackman-Harris 7'], check=True)
        print('  spectrum:', png, flush=True)


def summary(res, outdir):
    L = [f"# PCM1704 DAC — automated REW run ({time.strftime('%Y-%m-%d %H:%M')})", '',
         f"Source: XU208, 24-bit, 48 kHz unless stated. Test tone {F0} Hz. Analyser: Behringer UCA222 via 10k/10k attenuator leads.", '']
    if 'map' in res:
        m = res['map']
        L += ['## Channel mapping', '', '| Playing | UCA222 in1 (L) | UCA222 in2 (R) |', '|---|---|---|']
        L += [f"| {c} only | {m[c]['in1']} dBFS | {m[c]['in2']} dBFS |" for c in ('L', 'R')] + ['']
    if 'level' in res:
        L += ['## Level at the UCA222, 0 dBFS', '', f"L {res['level']['L']} dBFS, R {res['level']['R']} dBFS (keeper board: −5.13 dBFS).", '']
    if 'thd' in res:
        L += ['## THD and THD+N', '', '| DAC level | L THD | R THD | L THD+N | R THD+N |', '|---|---|---|---|---|']
        for lvl in (0, -3, -6, -10, -20, -30):
            a = next(r for r in res['thd'] if r['ch'] == 'L' and r['lvl'] == lvl)
            b = next(r for r in res['thd'] if r['ch'] == 'R' and r['lvl'] == lvl)
            L.append(f"| {lvl} dBFS | {a['thd']} dB | {b['thd']} dB | {a['thdn']} dB | {b['thdn']} dB |")
        L += ['', 'Keeper board at 0 dBFS: THD −90.9 / −93.1 dB, THD+N −74.8 / −73.6 dB. UCA222 loopback: THD −94.8 dB, THD+N −74.4 dB.', '']
    if 'lin' in res:
        L += ['## Low-level linearity (error re −20 dBFS reading)', '', '| DAC level | L error | L above floor | R error | R above floor |', '|---|---|---|---|---|']
        for lvl in (-60, -70, -80, -90, -100, -110, -120):
            a = next(r for r in res['lin'] if r['ch'] == 'L' and r['lvl'] == lvl)
            b = next(r for r in res['lin'] if r['ch'] == 'R' and r['lvl'] == lvl)
            L.append(f"| {lvl} dBFS | {a['err']:+.1f} dB | {a['above_floor']} dB | {b['err']:+.1f} dB | {b['above_floor']} dB |")
        L += ['', 'Below about 15 dB above the floor, noise adds to the reading. Keeper board: L within ±0.2 dB to −100 dBFS, R within ±0.5 dB to −90 dBFS.', '']
    if 'rates' in res:
        L += ['## Sample rates (L, 0 dBFS)', '', '| Rate | 24-bit confirmed | Level | THD | THD+N |', '|---|---|---|---|---|']
        L += [f"| {r['rate']} | {'yes' if r['format_ok'] else 'NO'} | {r['inFS']} dBFS | {r['thd']} dB | {r['thdn']} dB |" for r in res['rates']] + ['']
    if 'spurs' in res:
        L += ['## Bench spurs at 2–7 kHz (dBFS at the UCA222)', '', f"{res['spurs']['at_1k_multiples']}, floor {res['spurs']['floor']} dBFS.", '']
    open(os.path.join(outdir, 'summary.md'), 'w').write('\n'.join(L))


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    outdir = os.path.abspath(sys.argv[1]); os.makedirs(outdir, exist_ok=True)
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else ALL
    path = os.path.join(outdir, 'results.json')
    res = json.load(open(path)) if os.path.exists(path) else {}
    preflight()
    try:
        for t in ALL:
            if t not in only: continue
            print(f'== {t}', flush=True)
            t_spectrum(res, outdir) if t == 'spectrum' else globals()['t_' + t](res)
            json.dump(res, open(path, 'w'), indent=1)
    finally:
        stop()
    summary(res, outdir)
    print('Done:', os.path.join(outdir, 'summary.md'))


if __name__ == '__main__':
    main()
