import math, wave, sys, os
OUT = sys.argv[1]
FULL = 8388607  # 24-bit positive full scale

def amp(dbfs): return FULL * 10 ** (dbfs / 20)

def sine_block(freq, dbfs, fs):
    # One second: integer Hz gives a whole number of cycles, so the file loops seamlessly
    if dbfs is None: return [0] * fs
    a = amp(dbfs)
    return [round(a * math.sin(2 * math.pi * freq * n / fs)) for n in range(fs)]

def square_block(half_period, dbfs, fs):
    a = round(amp(dbfs)); per = 2 * half_period
    n = (fs // per) * per  # whole periods only
    return [a if (i % per) < half_period else -a for i in range(n)]

def write(name, left, right, fs, seconds):
    frames = bytearray()
    for l, r in zip(left, right):
        frames += l.to_bytes(3, 'little', signed=True) + r.to_bytes(3, 'little', signed=True)
    reps = max(1, round(seconds * fs / len(left)))
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(fs)
        w.writeframes(bytes(frames) * reps)
    print(f'{name:45s} {reps*len(left)/fs:5.1f} s  {fs} Hz')

fs = 44100
s = lambda f, d: sine_block(f, d, fs)
write('T1_1kHz_0dBFS.wav',              s(1000, 0),   s(1000, 0),   fs, 30)
write('T2_1kHz_-1dBFS.wav',             s(1000, -1),  s(1000, -1),  fs, 30)
write('T3a_L-60dBFS_R0dBFS_1kHz.wav',   s(1000, -60), s(1000, 0),   fs, 60)
write('T3b_L0dBFS_R-60dBFS_1kHz.wav',   s(1000, 0),   s(1000, -60), fs, 60)
write('T3c_L-80dBFS_R0dBFS_1kHz.wav',   s(1000, -80), s(1000, 0),   fs, 60)
write('T3d_L0dBFS_R-80dBFS_1kHz.wav',   s(1000, 0),   s(1000, -80), fs, 60)
sq = square_block(22, -6, fs)  # 44-sample period = 1002.3 Hz, exact edges
write('T4_square_1002Hz_-6dBFS.wav',    sq, sq, fs, 30)
for f in (20, 100, 1000, 10000, 20000):
    write(f'T5_{f}Hz_-6dBFS.wav',       s(f, -6),     s(f, -6),     fs, 30)
write('T6_digital_silence.wav',         s(0, None),   s(0, None),   fs, 60)
write('T7a_L0dBFS_Rsilent_1kHz.wav',    s(1000, 0),   s(0, None),   fs, 30)
write('T7b_Lsilent_R0dBFS_1kHz.wav',    s(0, None),   s(1000, 0),   fs, 30)
for r in (48000, 96000):
    b = sine_block(1000, -1, r)
    write(f'T8_1kHz_-1dBFS_{r//1000}k.wav', b, b, r, 20)
