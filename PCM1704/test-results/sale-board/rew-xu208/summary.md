# PCM1704 DAC — automated REW run (2026-12-08 17:57)

48 kHz unless stated. Test tone 997 Hz. Analyser: Behringer UCA222 via 10k/10k attenuator leads.

Source used for each test (the latest run of that test):

- map: XU208, 24-bit
- level: XU208, 24-bit
- thd: XU208, 24-bit
- lin: XU208, 24-bit
- rates: XU208, 24-bit
- spurs: XU208, 24-bit

## Channel mapping

| Playing | UCA222 in1 (L) | UCA222 in2 (R) |
|---|---|---|
| L only | -11.2 dBFS | -110.0 dBFS |
| R only | -107.6 dBFS | -11.3 dBFS |

## Level at the UCA222, 0 dBFS

L -5.05 dBFS, R -5.14 dBFS (keeper board: −5.13 dBFS).

## THD and THD+N

| DAC level | L THD | R THD | L THD+N | R THD+N |
|---|---|---|---|---|
| 0 dBFS | -90.2 dB | -92.7 dB | -72.9 dB | -73.0 dB |
| -3 dBFS | -88.4 dB | -93.6 dB | -71.1 dB | -71.2 dB |
| -6 dBFS | -87.5 dB | -90.6 dB | -68.7 dB | -68.8 dB |
| -10 dBFS | -84.5 dB | -89.2 dB | -65.7 dB | -65.8 dB |
| -20 dBFS | -82.3 dB | -83.8 dB | -57.9 dB | -57.9 dB |
| -30 dBFS | -74.5 dB | -74.4 dB | -46.6 dB | -46.6 dB |

Keeper board at 0 dBFS: THD −90.9 / −93.1 dB, THD+N −74.8 / −73.6 dB. UCA222 loopback: THD −94.8 dB, THD+N −74.4 dB.

## Low-level linearity (error re −20 dBFS reading)

| DAC level | L error | L above floor | R error | R above floor |
|---|---|---|---|---|
| -60 dBFS | -0.1 dB | 62.7 dB | +0.0 dB | 63.3 dB |
| -70 dBFS | -0.2 dB | 52.8 dB | +0.0 dB | 53.1 dB |
| -80 dBFS | -0.2 dB | 43.0 dB | +0.2 dB | 43.4 dB |
| -90 dBFS | +0.1 dB | 33.0 dB | +1.0 dB | 34.1 dB |
| -100 dBFS | +1.0 dB | 24.2 dB | +3.3 dB | 26.6 dB |
| -110 dBFS | +4.2 dB | 18.0 dB | +8.4 dB | 21.9 dB |
| -120 dBFS | +7.8 dB | 10.6 dB | +16.5 dB | 19.9 dB |

Below about 15 dB above the floor, noise adds to the reading. Keeper board: L within ±0.2 dB to −100 dBFS, R within ±0.5 dB to −90 dBFS.

## Sample rates (L, 0 dBFS)

| Rate | 24-bit confirmed | Level | THD | THD+N |
|---|---|---|---|---|
| 44100 | yes | -5.06 dBFS | -90.3 dB | -73.0 dB |
| 96000 | yes | -5.06 dBFS | -90.2 dB | -73.0 dB |
| 88200 | yes | -5.06 dBFS | -90.3 dB | -73.0 dB |
| 48000 | yes | -5.06 dBFS | -90.5 dB | -73.1 dB |
| 96000 | yes | -5.06 dBFS | -90.3 dB | -73.0 dB |
| 44100 | yes | -5.06 dBFS | -90.2 dB | -73.0 dB |
| 48000 | yes | -5.06 dBFS | -90.0 dB | -73.0 dB |

## Bench spurs at 2–7 kHz (dBFS at the UCA222)

[-93.6, -103.9, -96.9, -105.7, -103.7, -111.9], floor -127.5 dBFS.
