# PCM1704 DAC — board for sale: scope tests (PCM2706 source)

**Date:** 2026-12-08.
**Source:** PCM2706 USB board, 16-bit, 44.1 kHz, **stereo** (checked through CoreAudio: 2 channels), macOS volume 100 %.
**Scope:** Hanmatek DOS1102. Levels come from fitting a sine to the scope's waveform data over USB.

Probes:
- Tests 1, 4 and 5: both probes ×10. CH1 on J1 pin 3 (left, U2), CH2 on J1 pin 1 (right, U1).
- Tests 3, 6 and 7: the silent or measured channel on CH1 at ×1, the driven channel on CH2 at ×10.

The scripts are `scripts/scope/cap.py`, `delay.py`, `t6.py` and `t7.py`. The keeper's results are in `../RESULTS.md`.

## Bring-up notes

- **Supply current:** about 80 mA per ±15 V rail with the PCM2706 connected (2026-12-05). With no I²S, the DF1704 draws at least 75 mA more, and the keeper board does the same. That is why +15 V hit a 143 mA bench limit and looked like a short. See README step 0.
- **Repair:** U1 (right-channel PCM1704) pin 11, +VCC, was not soldered. The right output sat at about −0.25 V DC with no signal. It was reflowed, and the right channel then worked.
- **Firmware:** v1.1.0 flashed 2026-12-04 over UPDI, flash verified. The BODCFG fuse is 0xE5, so all fuses match the keeper.

## Channel identity

| File | J1 pin 3 (left) | J1 pin 1 (right) |
|---|---|---|
| Left only, 0 dBFS | 2.050 Vrms | 1.0 mV (scope floor at 1 V/div) |
| Right only, 0 dBFS | 0.5 mV | 2.063 Vrms |

The channels are the right way round. With LRP = 0, no swap.

## Test 1 — output level and channel balance (0 dBFS, 1 kHz)

| | Left | Right | Design | Keeper |
|---|---|---|---|---|
| Mean of 3 captures | 2.050 Vrms | 2.059 Vrms | 2.011 Vrms | 2.002 / 2.008 Vrms |

- **Balance:** within 0.04 dB.
- **Absolute level:** about 2 % above design. That is within the scope's ±3 % gain accuracy, which here includes ×10 probes.

## Test 3 — low-level linearity (−60 dBFS, 1 kHz)

| Channel | Mean of 5 captures | Relative to the same channel at 0 dBFS | Keeper |
|---|---|---|---|
| Left | 2.090 mV | −59.83 dB | −60.04 dB |
| Right | 2.097 mV | −59.84 dB | −59.99 dB |

Each reading is within the scope's spread at 20 mV/div: individual captures varied by about ±0.3 dB.

## Test 4 — square wave, 1002 Hz, −6 dBFS

- Equal ringing before and after each edge, at about 21 kHz. This is the DF1704's linear-phase 8× filter, in 24-bit mode.
- The two channels overlay exactly, as on the keeper.

Screenshots: `t4_square.png`, `t4_edge.png` (20 µs/div).

## Inter-channel timing

At 10 kHz, the right channel's phase lead over the left is **0.03 µs**, so the channels are time-aligned.

An earlier reading of exactly one sample (22.8 µs at 44.1 kHz, 20.95 µs at 48 kHz) was a test-setup error. `set24` had put the PCM2706 into its **mono** USB format. In that mode its I²S output carries the left sample in both halves of the frame and never carries the right channel. This was checked at the PCM2706's header with ±¼ FS DC test files; see `diagnostics/`. `set24.swift` now always chooses the format with the most channels.

## Test 5 — frequency response, −6 dBFS sines (44.1 kHz)

| Frequency | Left | Right | Keeper (CH1 / CH2) |
|---|---|---|---|
| 20 Hz | +0.13 dB | +0.05 dB | +0.16 / +0.06 dB |
| 100 Hz | +0.07 dB | +0.04 dB | +0.08 / +0.03 dB |
| 1 kHz | 0 dB (1.023 Vrms) | 0 dB (1.023 Vrms) | 0 dB |
| 10 kHz | −0.11 dB | −0.07 dB | −0.06 / −0.07 dB |
| 20 kHz | −0.27 dB | −0.22 dB | −0.28 / −0.16 dB |

- **Summary:** flat within ±0.3 dB from 20 Hz to 20 kHz. Each value is the mean of 2 captures.
- **Play the 44.1 kHz test WAVs with the PCM2706 at 44.1 kHz.** With the PCM2706 at 48 kHz, macOS resampled them and 20 kHz read −7.1 dB.

## Test 6 — DC offset and noise (digital silence)

| | Left | Right | Keeper (battery multimeter) |
|---|---|---|---|
| DC offset, scope (fine range) | +9.3 mV | +14.5 mV | +9 / +25 mV |
| **DC offset, battery multimeter** | **5.8 mV** | **11 mV** | +9 / +25 mV |
| Noise, filtered to about 40 kHz | 0.44 mV RMS | 0.47 mV RMS | 0.37–0.46 mV RMS (scope floor) |

- **Noise:** both readings are the scope's own floor, so the DAC's noise is below what this scope can measure.
- **DC offset:** the scope shares a USB ground with the source, so its DC reading moves a few mV with lead dress. The battery-multimeter figures (2026-12-08, J1 pin 2 as reference, digital silence playing) are the ones to quote: **5.8 mV left, 11 mV right**. The sign was not recorded; the scope read both as positive.

## Test 7 — crosstalk, 1 kHz at 0 dBFS, the other channel silent

| Direction | Measured | Setup floor | Notes |
|---|---|---|---|
| Right → left | −101.1 dB (18 µV) | −100.5 dB (CH1 tip on J1 GND) | At the setup's floor. The vector difference between the two is −106 dB |
| Left → right | −107.2 dB (9 µV) | Uncertainty floor −107.7 dB | At the measurement's noise limit |

**Summary:** channel separation is better than 100 dB at 1 kHz in both directions. The keeper measured better than 95 dB.

## REW run — PCM2706 source, 16-bit, 48 kHz (2026-12-08)

`run_all.py --source pcm2706 --only map,level,thd,spurs,spectrum`. Linearity, rate switching and the notch were left for the XU208. Full output: `rew-pcm2706/summary.md`, spectrum plots in the same folder.

- **Channel map:** correct. Left → UCA222 in1, right → in2; the other input about 80 dB down.
- **Level at the UCA222, 0 dBFS:** L −5.05, R −5.14 dBFS (keeper −5.13).
- **THD at 997 Hz:**

| DAC level | Left | Right | Keeper, XU208 24-bit |
|---|---|---|---|
| 0 dBFS | −89.9 dB | −92.5 dB | −90.9 / −93.1 dB |
| −6 dBFS | −85.1 dB | −85.8 dB | −90.0 / −89.8 dB |
| −20 dBFS | −73.8 dB | −72.8 dB | −86.9 / −77.7 dB |

- At full scale the board for sale matches the keeper within about 1 dB.
- Below full scale the harmonics stay at a fixed absolute size (about −95 to −100 dBFS), so they come from the setup, not the DAC. Don't quote these lower-level figures.
- **Bench spurs at 1 kHz multiples** are about 20 dB higher with the PCM2706 than with the XU208: −85.7 dBFS at 2 kHz, against −107.7. They dominate the spectrum plot, so **use the XU208 spectrum for the listing**. There is also a 50 Hz spur at about −99 dB re full scale.
- **THD+N** is about −71 dB, the UCA222's own floor.

## Power-on and power-off transients at J1 (2026-12-08)

Setup:
- Both probes ×10 at J1, ground clips on J1 pin 2. UCA222 attenuator leads still fitted, giving about 20k load per channel.
- PCM2706 connected with nothing playing. Bench ±15 V switched with both rails together.
- Single-shot capture triggered on the left channel rising past +0.18 V (+0.3 V for power-off).
- Script: `scripts/scope/trans.py`. The trigger level and Single mode have to be set on the scope; it won't accept them over USB.
- Captures: `transients/`.

| Event | Peak | Shape | Duration |
|---|---|---|---|
| Power-on (`pwr_on_1`, 50 ms/div; `pwr_on_2`, 2 ms/div) | **+0.76 V** | Step to +0.5 V for 3 ms, then about +0.3 V | About 14 ms, then 0 V |
| Power-off (`pwr_off_1`, 50 ms/div) | **+2.9 V** | Rises over 3 ms, decays to +0.5 V by 10 ms | +0.2 V tail for tens of ms |

- Both channels are identical, so the cause is the shared supply and start-up or shutdown sequence, not one channel's output stage.
- There is no output mute (by design), so an amplifier connected and switched on will pass these.
- **The power-off pulse is roughly a full-scale peak (2 Vrms = 2.83 V peak) for a few ms**, so it will be an audible pop.
- **Listing / use note:** switch the DAC on before the amplifier and switch the amplifier off first.
- This was measured with a bench supply, so the rail collapse rate in a real enclosure supply will differ.
- The keeper has not been measured for comparison.

## Thermal check (2026-12-08)

30 minutes of a 1 kHz −1 dBFS tone through the PCM2706, with the UCA222 attenuator leads as the only load. The board was in open air on the bench.

The regulators (LM317, LM337, both LT3042s, LT3094), the DF1704, both PCM1704s and the op-amps were all **just warm to the touch**. This was a finger check, with no temperatures measured. The check was in open air, so an enclosed case will run warmer.

## 192 kHz out-of-spec check — XU208 source (2026-12-08)

The DF1704 is specified for 32–96 kHz only. Method: README "192 kHz out-of-spec check", steps 1 and 3, plus the pitch and level part of step 2, all done on the scope. CH1 ×10 throughout. Test files are in `test-signals/hr/`, 24-bit, −20 dBFS. Captures: `hr192/`.

**Clocks at J5:**

| XU208 rate | SCK (pin 1) | LRCK (pin 4) | Ratio |
|---|---|---|---|
| 96 kHz | 24.5–24.6 MHz | 96.0 kHz | 256 f<sub>S</sub> |
| 192 kHz | 24.5–24.6 MHz | 192.0 kHz | **128 f<sub>S</sub>** (unsupported) |

The SCK readings are 24.576 MHz within the scope counter's resolution.

**Left output at J1:**

| File | Measured |
|---|---|
| 997 Hz at 96 kHz | 0.2022 Vrms, 997.0 Hz |
| 997 Hz at 192 kHz | 0.2035 Vrms, 997.0 Hz. Pitch exact, level within 0.06 dB |
| 77 kHz at 192 kHz | **19.000 kHz at 0.138 Vrms** (−3.3 dB re the tone); 77 kHz itself 4 mV |
| 85 kHz at 192 kHz | **11.000 kHz at 0.182 Vrms** (−0.9 dB); 85 kHz itself 2 mV |
| 90 kHz at 192 kHz | **6.000 kHz at 0.199 Vrms** (−0.15 dB); 90 kHz itself 4 mV |

**Conclusion:** at 192 kHz the DF1704 behaves as a 96 kHz DAC that drops every other sample.
- Content up to 48 kHz is reproduced normally, which is why music sounded fine on the keeper.
- Content at *f* = 48–96 kHz folds to 96 − *f* at nearly full level.

**Listing / use:** state 32–96 kHz support, and set the player to resample 176.4/192 kHz to 88.2/96 kHz. 176.4 kHz was not tested; with the 22.5792 MHz clock it should behave the same way, folding at 88.2 − *f*.

**Not done:** the 5-minute re-sync watch (README step 2).

## REW run — XU208 source, 24-bit, 48 kHz (2026-12-08) — figures for the listing

`run_all.py --source xu208`, all tests. Test tone 997 Hz. Analyser: UCA222 through the 10k/10k attenuator leads. Full output, including the spectrum plots for the listing, is in `rew-xu208/`.

- **Channel map:** correct. The undriven input reads 97–99 dB down (−110.0 / −107.6 dBFS against −11.2 / −11.3).
- **Level at the UCA222, 0 dBFS:** L −5.05, R −5.14 dBFS (keeper −5.13).

**THD and THD+N, 997 Hz, 20 Hz–20 kHz:**

| DAC level | Left THD | Right THD | THD+N (both) | Keeper THD L / R |
|---|---|---|---|---|
| 0 dBFS | **−90.2 dB (0.0031 %)** | **−92.7 dB (0.0023 %)** | −72.9 / −73.0 dB | −90.9 / −93.1 dB |
| −3 dBFS | −88.4 dB | −93.6 dB | −71.1 / −71.2 dB | −91.9 / −91.9 dB |
| −6 dBFS | −87.5 dB | −90.6 dB | −68.7 / −68.8 dB | −90.0 / −89.8 dB |
| −10 dBFS | −84.5 dB | −89.2 dB | −65.7 / −65.8 dB | −84.9 / −83.4 dB |
| −20 dBFS | −82.3 dB | −83.8 dB | −57.9 / −57.9 dB | −86.9 / −77.7 dB |
| −30 dBFS | −74.5 dB | −74.4 dB | −46.6 / −46.6 dB | — |

- THD+N is the UCA222's own floor (loopback −74.4 dB), so it measures the interface, not the DAC.
- **Quote the 0 dBFS THD only.** At lower levels the absolute harmonic level stays roughly fixed, so the bench limits the reading.

**Linearity (level error relative to −20 dBFS, from the FFT):**

| DAC level | Left | Right | Keeper L / R |
|---|---|---|---|
| −60 dBFS | −0.1 dB | 0.0 dB | −0.1 / 0.0 dB |
| −70 dBFS | −0.2 dB | 0.0 dB | −0.2 / −0.1 dB |
| −80 dBFS | −0.2 dB | +0.2 dB | −0.2 / 0.0 dB |
| −90 dBFS | +0.1 dB | +1.0 dB | −0.2 / +0.5 dB |
| −100 dBFS | +1.0 dB | +3.3 dB | +0.2 / +1.7 dB |
| −110 dBFS | +4.2 dB | +8.4 dB | +1.4 / +5.3 dB |
| −120 dBFS | +7.8 dB | +16.5 dB | +3.0 / +11.8 dB |

- **Left:** within ±0.2 dB to −90 dBFS. Below that the noise floor adds, since the tone is only 11–24 dB above it.
- **Right:** within ±0.2 dB to −80 dBFS, then reads high, with the tone still 20–27 dB above the floor. It behaves like a fixed component at about −104 dB re full scale adding to the signal.
- **The keeper's right channel does the same**, slightly smaller. RESULTS.md put that down to a low-bit error in the keeper's salvaged right-hand PCM1704. Seeing it on both boards' right channel makes a systematic cause more likely: pickup on the bench or board, or digital feedthrough. That is **unconfirmed**.

**Rate switching:** 44.1 → 96 → 88.2 → 48 → 96 → 44.1 → 48 kHz, all formats correct. The level was −5.06 dBFS at every rate and THD −90.0 to −90.5 dB.

**Bench spurs at 2–7 kHz:** −93.6, −103.9, −96.9, −105.7, −103.7, −111.9 dBFS at the UCA222, with a floor of −127.5. The keeper's run read −100 to −115.

**Spectrum plots (`rew-xu208/`):**
- The labelled H2–H5 are the real 997 Hz harmonics.
- The taller unlabelled lines at exact 1 kHz multiples, and the 50 Hz line at about −97 dB re full scale, come from the bench's USB/ground loop. They are not in the keeper's write-up at this level, so the bench was noisier today.
- If the plot goes in the listing, add a caption saying so, or re-run on a quieter bench.

## Notch measurement — XU208, 24-bit, 0 dBFS, 1020 Hz (2026-12-08) — THD figures for the listing

Setup:
- Tom's stripboard twin-T analyser (v1: polyester capacitors, hand-matched; NE5532 in U1, LM4562 in U2). Powered from the same ±15 V bench supply as the DAC.
- DAC J1 (one channel, against pin 2) → notch J1. Notch J3 → UCA222 input 1 through the 10k/10k attenuator lead. `notch.py` calibrates the whole path at each harmonic, so the attenuator's 6 dB is corrected.
- `notch.py tune` at ×1 (JP1/JP2 open), then `measure` at ×121 (JP1 and JP2 fitted), with a −50 dBFS calibration tone at each harmonic.
- Results are in `notch-buffered/` (J2 on 2–3, NE5532 buffer driving the twin-T, both channels) and `notch-direct/` (J2 on 1–2, left only).

| | Null | Depth at ×1 | H2 | H3 | H4 | H5 | H6 | H7 | H8 | H9 | **THD H2–H9** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Left, buffered | 1019.94 Hz | 53.8 dB | −112.4 | −130.2 | −120.0 | −104.2 | −110.3 | −101.4 | −110.2 | −108.5 | **−98.2 dB (0.0012 %)** |
| Left, direct drive | 1019.94 Hz | 52.8 dB | −111.7 | ≤ −128.8 | −118.7 | −104.3 | −110.5 | −101.3 | −110.1 | −108.4 | −98.2 dB |
| Right, buffered | 1019.92 Hz | 53.5 dB | **−94.9** | −120.6 | −114.8 | −120.0 | −113.0 | −113.7 | −113.8 | −117.3 | **−94.6 dB (0.0019 %)** |
| Left, direct UCA222 (997 Hz) | — | — | −92.3 | −99.5 | −113.0 | −113.2 | −108.4 | −100.9 | −107.3 | −108.1 | −90.2 dB |
| Right, direct UCA222 (997 Hz) | — | — | −95.4 | −99.8 | −108.9 | −109.2 | −111.9 | −113.9 | −114.6 | −113.4 | −92.7 dB |

All levels are dB re the fundamental. The direct rows come from the `rew-xu208` spectra.

**Interpretation:**
- **Direct and buffered drive agree within 2 dB on the left.** The twin-T's load of about 2.4 kΩ on the DAC output does not change its distortion.
- **H6–H9 agree with the plain UCA222 measurement within about 3 dB on both channels.** That cross-checks the notch calibration.
- **Left:** dominated by high-order odd harmonics (H7 −101, H5 −104 dB). H2 and H3 in the direct run (−92 / −100 dB) were the UCA222's own distortion.
- **Right:** dominated by **H2 at −95 dB**, which the direct run also shows (−95.4 dB). The same analyser read H2 at −112 dB on the left, so this H2 is the right channel's own. It is an even-order asymmetry somewhere in the right channel. It is not a fault at this level, but the two channels differ. The keeper has not been notch-measured for comparison.
- **H5 disagrees** between the notch (1020 Hz) and the direct run (997 Hz) by about 10 dB on both channels, in opposite directions: L −104 vs −113, R −120 vs −109. The two runs used different test frequencies. **Unresolved.**
- The analyser's own distortion is not subtracted. Harmonics 15–40 dB above the analyser floor are measurements, not limits.

**Listing figures:** THD at 0 dBFS (2 Vrms), 1 kHz, H2–H9: **left −98 dB (0.0012 %), right −95 dB (0.0019 %)**. Measured with a calibrated twin-T notch and a 24-bit source.

## Not done yet

- **`watch_step.py`:** the no-source DC and the step when the source connects. Deferred along with the no-MCLK current question.
- **192 kHz 5-minute re-sync watch** (README step 2).
- **Soak test:** about an hour of music, about 5 power cycles and about 5 source replugs.
- **Keeper transients:** not measured, so there is nothing to compare the power-off pulse with.
