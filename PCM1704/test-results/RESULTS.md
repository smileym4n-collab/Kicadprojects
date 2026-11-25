# PCM1704 DAC — bench results

**Board: the keeper (not the one for sale).** U1 (right channel) and U2 (left channel) are both plain-grade PCM1704U, but from different batches. U1 shows the low-level error in Test 10. The board for sale needs its own test run, and its listing figures must come from that run, not from this one.

Tests 1–8 run 2026-11-24. Source: Mac → PCM2706 USB board (16-bit, 44.1 kHz), output volume 100 %. Tests 8b–10 run 2026-11-25 with the XU208 (XMOS) as the source.
Scope: Hanmatek DOS1102 (8-bit). Readings were taken over USB, and the levels come from fitting a sine to the scope's waveform data.
CH1/CH2 are scope channels. Which DAC output each one was on is not recorded.

## Test 1 — output level and channel balance (0 dBFS, 1 kHz)

| CH1 | CH2 | Design |
|---|---|---|
| 2.002 Vrms | 2.008 Vrms | 2.011 Vrms |

- Channel balance is within 0.03 dB.
- This was measured right after the source was reconnected with the DAC already on, so it also confirms firmware v1.1.0 restores output without a power cycle.

Screenshot: `T1_1kHz_0dBFS_both-channels.png`.

## Test 3 — low-level linearity (−60 dBFS, 1 kHz)

| Channel | Measured | Relative to the 0 dBFS channel |
|---|---|---|
| First | 1.996 mV RMS | −60.04 dB |
| Second | 1.985 mV RMS | −59.99 dB |

Both are clean sines. The on-screen trace width is the scope's own noise at 20 mV/div, its most sensitive range.
Screenshots: `T3_-60dBFS_first-channel.png`, `T3_-60dBFS_second-channel.png`.

## Test 4 — 1 kHz square wave, −6 dBFS

- The edge rings equally before and after it, at about 21 kHz. This is the linear-phase response of the DF1704 8× oversampling filter, which confirms the filter is running in 24-bit mode.
- The two channels overlay almost exactly.

Screenshots: `T4_square_1kHz_-6dBFS_both-channels.png`, `T4_square_edge_20us-div_averaged.png`.

## Test 5 — frequency response, −6 dBFS sines

Levels are relative to 1 kHz on the same channel. The 1 kHz and 20 kHz values are the average of four captures; the rest are single captures.

| Frequency | CH1 | CH2 |
|---|---|---|
| 20 Hz | +0.16 dB | +0.06 dB |
| 100 Hz | +0.08 dB | +0.03 dB |
| 1 kHz | 0 dB (1.015 Vrms) | 0 dB (1.020 Vrms) |
| 10 kHz | −0.06 dB | −0.07 dB |
| 20 kHz | −0.28 dB | −0.16 dB |

- **Absolute level:** −6 dBFS should give 1.002 Vrms. The measured 1.015 and 1.020 Vrms are within the scope's ±3 % gain accuracy.
- **Repeatability:** about ±0.05 dB at 1 kHz, so readings below about 0.1 dB are at the scope's limit.
- **Summary:** flat within ±0.3 dB from 20 Hz to 20 kHz. The design (3rd-order Butterworth at 40 kHz) predicts −0.07 dB at 20 kHz.

## Test 6 — noise and DC offset

**Noise (digital silence playing):**
- With the scope filtered to about 40 kHz, CH1 reads 0.37–0.46 mV RMS.
- With the probe tip shorted to GND, it reads the same (0.46 mV RMS).
- So all of that is the scope's own floor. The DAC's noise is below what this scope can measure.
- With a shielded lead to J1, only rare spikes of 10 mV or less remain. They dropped when the leads were improved, so they are most likely probe pickup.

**DC offset, source playing:**
- About +10 to +40 mV, varying with how the probe leads are run. The scope and the source share the Mac's USB ground, which makes a ground loop.
- Corrected for the scope's own +2 mV zero offset, the first reading was +26 mV.
- All readings are within the PCM1704's bipolar-zero spec (±28 mV typical, ±57 mV maximum).
- **Battery multimeter, J1 output to J1 GND, digital silence playing:** **+9 mV** on one channel and **+25 mV** on the other. Both are within the PCM1704's typical bipolar-zero error. This is the figure to quote.

**DC offset, no source (DAC powered with no I²S or MCLK):**
- About **−0.24 V DC** on both outputs (−254 mV and −231 mV). This was measured after one power-up only, so the value may differ between power-ups.
- With no clocks, the PCM1704s hold their power-up code. The output is DC-coupled with no mute, so this reaches the next stage.
- When the source's clocks arrive, both outputs step cleanly by about +0.27 V to the normal offset. Mute the preamp, or start the source, before unmuting.

Screenshot: `T6_output_DC_step_when_source_connects.png` (500 ms/div, 200 mV/div).

## Test 7 — crosstalk, 1 kHz at 0 dBFS, other channel digital silence

**Method:**
- CH2 (×10) is on the driven output and CH1 (×1, 20 mV/div) on the silent one.
- In each of 30 fresh frames, the 1 kHz component on CH1 is fitted, with its phase referenced to CH2, and the 30 results are averaged as vectors. This gets below the scope's 8-bit noise.
- To find the setup's own floor, the measurement was repeated with the CH1 tip on J1 GND.

| Direction | Measured | Notes |
|---|---|---|
| Left → right | −101.7 dB (17 µV) | Same size and phase as the grounded-tip floor (−101.6 dB). This is the setup's leakage (scope and probe grounds); the DAC's own crosstalk is below about −105 dB. |
| Right → left | −95.0 dB (36 µV) | Differs from the floor, so roughly −100 dB of it is real. The floor was only measured in the left-driven probe arrangement. |

**Summary:** channel separation is better than 95 dB at 1 kHz in both directions.

## Test 8 — distortion (REW 5.40 + Behringer UCA222)

**Method:**
- REW's sine generator (1 kHz, 24-bit with 16-bit dither) feeds the PCM2706 at 48 kHz, which drives the DAC.
- The DAC output goes to the UCA222 line input. RTA settings: 64k FFT, Blackman-Harris 7 window, 8–16 averages, 20 Hz–20 kHz bandwidth.
- The UCA222 input clips at about 1.28 Vrms, so the highest test level was −6 dBFS (1.0 Vrms). Full scale could not be measured.

**UCA222 loopback floor (its own output into its own input):**
- THD −91 to −95 dB.
- THD+N about −75 dB, limited by the UCA222's noise.

**DAC, left channel:**

| DAC level | Output | THD | THD+N |
|---|---|---|---|
| −30 dBFS | 63 mV | −64.1 dB | −50.8 dB |
| −20 dBFS | 0.2 V | −74.9 dB | −62.9 dB |
| −10 dBFS | 0.63 V | −80.7 to −82.9 dB | −71.7 to −73.5 dB |
| −6 dBFS | 1.0 V | −81.9 to −85.6 dB | −73.4 to −73.9 dB |

**DAC, right channel:**
- −10 dBFS: THD −81.9 dB, THD+N −72.1 dB.
- −6 dBFS: THD −83.4 dB, THD+N −73.8 dB.

**Interpretation (corrected 2026-11-25, see Test 8b):**
- **THD+N** is at the UCA222's own floor (−74.3 dB in loopback at the same input level), so it measures the interface, not the DAC.
- **The THD figures above are pessimistic and should not be quoted.**
  - The test bench has fixed spurs at every multiple of 1 kHz (−98 to −115 dBFS at the UCA222), most likely from the 1 ms USB frame rate.
  - A 1 kHz test tone puts its harmonics exactly on those spurs, so REW counted the spurs as distortion. That is why the "harmonics" appeared fixed in absolute size whatever the signal level.
  - The UCA222 loopback figures (THD −91 to −95 dB) were also taken at 1 kHz and may include the same spurs.
- No 50 Hz hum spur is visible above the −110 dBFS floor.
- There is one out-of-band spur near 23 kHz, outside the 20 kHz measurement band.

Chart: `REW_1kHz_-6dBFS_left_spectrum.png`. It is drawn from REW's RTA data and scaled to the DAC's full scale. This run measured THD −82.5 dB and THD+N −73.7 dB.

## Test 8b — distortion via the XU208, 997 Hz (2026-11-25)

**Method:**
- REW's sine generator feeds the XU208 (XMOS USB, 48 kHz, device volume 0 dB), which drives the DAC over I²S.
- **Stream format:** macOS had the XU208 set to 16-bit, although it supports 24-bit. The first runs (the bench spur checks and the loopback below) therefore went out at 16-bit, with REW's 24-bit dither, which is too small to dither a 16-bit stream. The format was then set to 24-bit (8 bytes/frame), confirmed during playback, and the results table below was re-measured at 24-bit.
- The DAC output goes to the UCA222 through attenuator leads: 10k series plus 10k shunt per channel, inside the phono plug. 0 dBFS from the DAC arrives at −5.1 dBFS on the UCA222, so full scale can now be measured without clipping.
- RTA settings: 128k FFT (0.37 Hz bins), Blackman-Harris 7 window, 8 averages, 20 Hz–20 kHz bandwidth.
- **The test tone is 997 Hz, not 1 kHz.** The bench has spurs at every 1 kHz multiple (table below). At 997 Hz the n-th harmonic sits 3n Hz away from them, at least 16 bins, so REW measures the real harmonics.

**Bench spurs at 1 kHz multiples (left input, DAC playing 997 Hz at −20 dBFS):**

| 1 kHz | 2 kHz | 3 kHz | 4 kHz | 5 kHz | 6 kHz | 7 kHz | Floor between them |
|---|---|---|---|---|---|---|---|
| (fundamental skirt) | −107.7 | −100.1 | −101.5 | −110.1 | −111.0 | −114.7 dBFS | about −128 dBFS |

- They are also present, at around −107 dBFS, with the generator stopped.
- **With the leads unplugged at J1** (UCA222 inputs still terminated by the 10k shunt resistors), every 1 kHz multiple is at the −127 dBFS floor on both inputs. So the spurs come in through the DAC connection, not from the UCA222.
- The likely route is the ground loop: Mac USB → XU208 → DAC GND → lead shield → UCA222 → Mac USB. This rig cannot rule out the DAC output itself carrying them.
- Either way they are 103–120 dB below the DAC's 2 Vrms full scale. In normal use (XU208 in the preamp, no UCA222) this particular loop does not exist.

**Results, 24-bit stream (THD relative to the fundamental, H2–H20, 20 Hz–20 kHz):**

| DAC level | Left THD | Right THD | Left THD+N | Right THD+N |
|---|---|---|---|---|
| 0 dBFS | **−90.9 dB (0.0029 %)** | **−93.1 dB (0.0022 %)** | −74.8 dB | −73.6 dB |
| −3 dBFS | −91.9 dB | −91.9 dB | −74.2 dB | −72.1 dB |
| −6 dBFS | −90.0 dB | −89.8 dB | −73.0 dB | −70.0 dB |
| −10 dBFS | −84.9 dB | −83.4 dB | −70.6 dB | −66.5 dB |
| −20 dBFS | −86.9 dB | −77.7 dB | −62.5 dB | −54.0 dB |
| −30 dBFS | −78.2 dB | −76.4 dB | −52.5 dB | −47.4 dB |

The earlier 16-bit run gave the same THD at 0 dBFS to within 0.6 dB (−91.1 / −92.5 dB), with THD+N about 1 dB worse.

**UCA222 loopback at 997 Hz (its output into its own input, set to match the levels the DAC produced at the UCA222):**

| UCA222 input level | Matches DAC level | Loopback THD | Loopback THD+N | DAC THD, 24-bit (L / R) |
|---|---|---|---|---|
| −5.1 dBFS | 0 dBFS | −94.8 dB | −74.4 dB | −90.9 / −93.1 dB |
| −11.1 dBFS | −6 dBFS | −96.7 dB | −71.9 dB | −90.0 / −89.8 dB |
| −25.1 dBFS | −20 dBFS | −87.5 dB | −58.9 dB | −86.9 / −77.7 dB |

With no DAC in the loop, the 1 kHz spurs are at or near the floor (−118 to −127 dBFS), which confirms that they come in through the DAC connection.

**Interpretation:**
- **THD at full scale is −91 to −93 dB**, measured directly.
  - The analyser's own THD at the same input level is −94.8 dB, so part of that figure is the UCA222.
  - Subtracting powers would put the DAC's own figure at about −93 dB (L) and −97 dB (R). That is only an estimate: harmonics from two sources add with unknown phase.
  - Quote the measured −91 dB as the conservative figure.
- **At −6 and −10 dBFS the DAC is clearly worse than the analyser** (−83 to −90 dB vs −96.7 dB), so that distortion is the DAC's. Its harmonics (H2–H5 about −89 to −98 dB re the fundamental, about 100–108 dB below DAC full scale) are well above the floor. A level-dependent pattern like this is typical of R-2R bit-weight errors, but this test cannot prove the cause.
- **At −20 dBFS and below, the harmonics are close to the noise floor** and the loopback is no better than the DAC. The peak in a ±3-bin search is then partly noise, so those THD figures are upper limits, and run-to-run spread is large (the right channel read −84.7 dB at −20 dBFS in the 16-bit run).
- **THD+N is mostly the UCA222's noise floor.** At 0 dBFS the DAC reads −73.6 to −74.8 dB and the loopback −74.4 dB.
- **Test 8's fixed-level harmonics** came from the 1 kHz test frequency (bench spurs), not from the PCM2706's 16-bit path.

## Test 9 — sample rates, 24-bit (2026-11-25)

**Method:**
- The XU208's hardware rate was switched in CoreAudio while REW kept generating at 48 kHz. macOS resamples to the device rate, and the device rate and 24-bit format were read back during playback.
- Order: 44.1 → 96 → 88.2 → 48 → 96 → 44.1 → 48 kHz. That includes four changes of clock family (44.1k ↔ 48k, i.e. MCLK oscillator changes) without power-cycling the DAC.
- 997 Hz at 0 dBFS, left channel.

| Rate | Level at UCA222 | THD | THD+N |
|---|---|---|---|
| 44.1 kHz | −5.13 dBFS | −90.7 / −91.1 dB | −73.8 dB |
| 48 kHz | −5.13 dBFS | −91.0 / −90.7 dB | −73.8 dB |
| 88.2 kHz | −5.13 dBFS | −90.9 dB | −73.8 dB |
| 96 kHz | −5.13 dBFS | −90.9 / −90.8 dB | −73.8 dB |

- All four rates play at the same level and distortion, and every rate change recovered on its own, with no reboot.
- The same sequence at 16-bit gave identical results.
- **The XU208 offers 176.4–768 kHz as well. The DF1704 accepts 32–96 kHz only** (design review), so those rates were not tried. The source must be limited to 96 kHz.

## Test 10 — low-level linearity, 997 Hz, 24-bit (2026-11-25)

**Method:**
- The level of the 997 Hz tone is read from REW's FFT (128k, 16 averages) at each DAC level, relative to the −20 dBFS reading.
- The FFT pulls the tone out of the broadband noise, so it can be measured well below the UCA222's THD+N floor. The floor near 1.5 kHz is about −128 dBFS per bin at the UCA222.
- 'Above floor' is how far the tone stands above that floor; below about 15 dB, noise starts to add to the reading.

| DAC level | Left error | Left above floor | Right error | Right above floor |
|---|---|---|---|---|
| −60 dBFS | −0.1 dB | 67 dB | 0.0 dB | 65 dB |
| −70 dBFS | −0.2 dB | 57 dB | −0.1 dB | 54 dB |
| −80 dBFS | −0.2 dB | 47 dB | 0.0 dB | 44 dB |
| −90 dBFS | −0.2 dB | 37 dB | +0.5 dB | 35 dB |
| −100 dBFS | +0.2 dB | 27 dB | +1.7 dB | 26 dB |
| −110 dBFS | +1.4 dB | 18 dB | +5.3 dB | 20 dB |
| −120 dBFS | +3.0 dB | 11 dB | +11.8 dB | 16 dB |

**Interpretation:**
- **Left: linear within ±0.2 dB down to −100 dBFS.** The rise at −110 and −120 dBFS is mostly the noise floor adding to a tone only 11–18 dB above it.
- **Right: linear within ±0.5 dB down to −90 dBFS, then reads high**: +1.7 dB at −100 dBFS, rising to +12 dB at −120 dBFS. The tone is still 16–26 dB above the floor there, so most of this is real. It is a fixed small output that adds to the signal, which points to a low-bit error in the right-hand PCM1704 (the chips are salvaged, grade unknown). In absolute terms it is about 110 dB below full scale.
- **The first run at 16-bit** (before the stream format was corrected) lost the tone entirely at −100 dBFS: a −100 dBFS sine rounds to zero at 16-bit without proper dither. This confirmed that the stream really is 24-bit for the run above.

Raw data: REW RTA readings, saved as JSON in the session scratchpad (not kept).
