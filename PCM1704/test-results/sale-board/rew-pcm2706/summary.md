# PCM1704 DAC — automated REW run (2026-12-08 16:30)

48 kHz unless stated. Test tone 997 Hz. Analyser: Behringer UCA222 via 10k/10k attenuator leads.

Source used for each test (the latest run of that test):

- map: PCM2706, 16-bit (16-bit TPDF dither)
- level: PCM2706, 16-bit (16-bit TPDF dither)
- thd: PCM2706, 16-bit (16-bit TPDF dither)
- spurs: PCM2706, 16-bit (16-bit TPDF dither)

## Channel mapping

| Playing | UCA222 in1 (L) | UCA222 in2 (R) |
|---|---|---|
| L only | -11.2 dBFS | -91.3 dBFS |
| R only | -91.0 dBFS | -11.3 dBFS |

## Level at the UCA222, 0 dBFS

L -5.05 dBFS, R -5.14 dBFS (keeper board: −5.13 dBFS).

## THD and THD+N

| DAC level | L THD | R THD | L THD+N | R THD+N |
|---|---|---|---|---|
| 0 dBFS | -89.9 dB | -92.5 dB | -71.0 dB | -71.1 dB |
| -3 dBFS | -88.6 dB | -91.2 dB | -68.7 dB | -68.8 dB |
| -6 dBFS | -85.1 dB | -85.8 dB | -66.1 dB | -66.1 dB |
| -10 dBFS | -81.1 dB | -83.6 dB | -62.5 dB | -62.6 dB |
| -20 dBFS | -73.8 dB | -72.8 dB | -53.5 dB | -53.4 dB |
| -30 dBFS | -60.1 dB | -60.8 dB | -42.8 dB | -42.8 dB |

Keeper board at 0 dBFS: THD −90.9 / −93.1 dB, THD+N −74.8 / −73.6 dB. UCA222 loopback: THD −94.8 dB, THD+N −74.4 dB.

## Bench spurs at 2–7 kHz (dBFS at the UCA222)

[-85.7, -86.1, -88.5, -91.6, -96.6, -108.3], floor -126.8 dBFS.
