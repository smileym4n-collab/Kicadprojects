# TPA3250PFFB — Bench Acceptance Test Plan

Purpose: decide, by measurement, whether this build meets the brief —
**USB audio to 96/24, aux input, volume/source select, external 24 V, high-fidelity Class D.**

Current state (2026-12-03): schematic verified, layout provisional, **nothing bench tested on this board.**
The PFFB loop was bench-proven on PCM3250-SPLIT, but this board has a different layout and 10 µH HCF-2013
inductors, so none of those results carry over automatically.

All limits marked **(prov.)** are proposed targets, not datasheet guarantees. Adjust them before testing
if you disagree, then don't move them after seeing the results.

---

## 0. Before first power

### 0.1 Design items to close first
- [x] DRC faults from 2026-12-03: C19 (C_START) B.Cu stub missing; GND vias at y = 219.38 on L2's mounting pad. (Fixed by 2026-12-04.)
- [x] Remaining DRC errors: USB_VBUS via size, CONTROL starved thermals, the two sub-0.12 mm clearances. (2026-12-04: multiboard DRC 0 errors, 0 real unconnected.)
- [x] U1/U2 op-amp: OPA1656 (schematic and PCB agree, 2026-12-04).
- [x] ISOUSB211: the DPRQ1 on order is a drop-in. Same DP SSOP-28 package and identical pin table (TI SLLSFC5D vs the -Q1 datasheet); -Q1 only adds AEC-Q100 and -40 to +125 °C.
- [ ] NJW1195A vs NJW1195 symbol value — correct the BOM.

### 0.2 Firmware needed before the relevant tests

| Firmware | Needed for |
|---|---|
| ATtiny: NJW1195 DIFF-mode codes (Input1 = DAC `010001`, Input2 = AUX `011100`), volume registers 1A/1B, TPA_RESET / ESP_MUTE / FAULT handling | Any audio through the volume stage (sections 3 onward) |
| ESP32-S3: UAC2 asynchronous with feedback endpoint, 44.1/48/88.2/96 kHz, 16/24-bit, I2S stopped ≥ 100 ms on rate change, CLK_SEL switched only while stopped | Section 6 (USB) |

Sections 1–5 use the **AUX input (J14)** and need only the ATtiny firmware, so the amplifier can be
qualified before the USB firmware exists.

### 0.3 Unpowered checks (each board)
- [ ] Visual: electrolytic polarity (C45/C46 1000 µF and the rail bulk caps), D1, D2 (flyback across K1 A1/A2), IC orientation (U3, U21, IC1, IC3, U17).
- [ ] Resistance to GND on every rail — PVDD_24V, +12V_BUCK, +12V_OPAMP, VDD_TPA, GVDD_AB/CD, +5V_SYS, ±7VA, +3V3_DAC, 3V3_MCU, MCU-3V3, 3V3_ISO, 3V3_CLK. Record values; anything under ~100 Ω needs explaining before power.
- [ ] Speaker outputs: J3 and J4 — check neither pin is shorted to GND or to each other.
- [ ] Inter-board cables: check pin 1 to pin 1 continuity on every JST lead (J8–J19, J9–J5, J18–J2, J12–J1, J21–J23).

---

## 1. Equipment

| Item | Notes |
|---|---|
| Bench PSU, 0–30 V, adjustable current limit, ≥ 5 A | Bring-up and 4 Ω full-power tests. The ~3 A external SMPS can't sustain both channels near clip into 4 Ω. |
| The 24 V external SMPS | Final-configuration tests (section 7). |
| Hanmatek DOS1102 scope | Stability, ripple, pops. Two channels + math A−B for the differential output. |
| Function generator (available) | Stimulus for sections 3–5, into AUX (J14), generator ground to board GND. Use it for square-wave, sweep, gain, frequency-response and noise tests. **For THD tests (4.5) the source must be cleaner than the amplifier**: check the generator's harmonic-distortion spec. Typical function generators are −50 to −70 dBc, far worse than the target, so for 4.5 use the UCA222 output (≈ −90 dB) or a dedicated low-distortion oscillator. |
| Dummy loads: 8 Ω and 4 Ω, non-inductive, ≥ 50 W each, ×2 | Plus film caps 100 nF, 470 nF, 2 µF (≥ 100 V) for capacitive-load tests. |
| REW + UCA222 | Frequency response 20 Hz–20 kHz, noise, THD down to its own floor (≈ −90 dB). |
| Notch analyser (twin-T, not built yet) | Needed to resolve 1 kHz THD below the UCA222 floor. |
| **Measurement interface — to be built** (design: `../BTL_Interface/DESIGN-NOTES.md`; use range /16 at full power, /4 at 1 W, /1 ×10 for idle noise) | Sits between J3/J4 and the analyser (UCA222 or notch analyser). (1) Differential input: subtracts the two BTL legs, each at PVDD/2 ≈ 12 V DC, so no analyser ground ever touches a speaker terminal. (2) ≥ 20 dB attenuation: about 13 Vrms full output down to the analyser's input range. (3) Low-pass (passive RC first, then active C0G stages), flat to 20 kHz and ≥ 40 dB down at 450 kHz: keeps the switching residue out of the analyser's input stage, where it would eat headroom and intermodulate into false distortion and noise (the AES17 filter idea). Output is single-ended. Needed for the analyser side of 4.3–4.6; the scope (math A−B) is enough for 4.1–4.2. |
| Thermocouple or IR thermometer | Section 5. |
| Sensitive test speaker | Pop/click listening checks. |

### Safety notes
- **BTL output: neither speaker terminal is ground.** Never connect a scope ground clip or the UCA222
  ground to J3/J4. Clip scope grounds to board GND only, probe each leg, and use math A−B.
- Each output leg carries ≈ 12 V DC plus the 450 kHz switching residue. AC-couple anything that
  isn't designed for it.
- Note whether the 24 V SMPS output is earthed or floating; the scope and the Mac are both earthed,
  so ground loops can show up as hum in measurements that isn't in the amplifier.

---

## 2. Power bring-up (POWER board alone, no cables)

Start with the bench PSU at **16–18 V, 300 mA limit**. Going much lower is pointless: U6 (L7812, relay
coil) and U5 (12 V buck) both need headroom above 12 V.

| # | Test | Pass |
|---|---|---|
| 2.1 | Input current, relay off | Stable, no current-limit hit. Record value. |
| 2.2 | Reverse polarity at J7 (bench PSU, 100 mA limit) | Q1 blocks; no rail comes up; no current beyond leakage. |
| 2.3 | K1 via J22 "P S/W" | Relay pulls in; PVDD_24V present; coil current sane; D2 clamps the turn-off spike (scope across coil). |
| 2.4 | Raise to 24 V, 1 A limit. Measure each rail | +5V_SYS 5.0 V; +12V_BUCK 12 V; ±7VA ≈ ±7.03 V; +3V3_DAC 3.29 V; +12V_OPAMP, VDD_TPA, GVDD ≈ 12 V less RC drop. All within ±3 %. |
| 2.5 | Ripple, 20 MHz BW, short ground spring | Record p-p on each rail at the switching frequencies (U4/U5 LMR51430, IC1 LTC3260 500 kHz). Target (prov.): ±7VA and +3V3_DAC < 2 mV p-p. |
| 2.6 | PVDD_SENSE (J8 pin 10) | ≈ 2.2 V at PVDD = 24 V; scales linearly with PVDD. |
| 2.7 | Load step on +5V_SYS (≈ 300 mA) and ±7VA (≈ 50 mA) | No oscillation, no ringing > a few cycles. |
| 2.8 | Thermal, 10 min at 24 V with representative loads | U4, U5, IC1, IC2, U6 below 70 °C (prov.). |

## 3. CONTROL board (POWER + CONTROL, AMP not connected)

| # | Test | Pass |
|---|---|---|
| 3.1 | CONTROL rails: 3V3_MCU, MCU-3V3, 3V3_ISO, 3V3_CLK, +3V3_DAC at U21, ±7 V at IC3 (1195-7V±) | Within ±3 %. |
| 3.2 | Y1 / Y2 | 22.5792 MHz and 24.576 MHz present on MCLK_ESP; CLK_SEL switches between them. Frequency within ±50 ppm. |
| 3.3 | ATtiny programs via its header; NJW1195 accepts volume/selector writes | Level at J12/J21 changes as commanded; selector switches DAC ↔ AUX. |
| 3.4 | AUX in (J14) 1 kHz, measure differential at J12 / J21, volume 0 dB | Gain as designed; L/R balance ≤ 0.1 dB; correct polarity (+ in gives + at pin marked L+/R+). |
| 3.5 | Volume tracking: 0, −10, −20, −40, −60 dB | Each step within ±0.5 dB of setting (prov.); L/R track within 0.2 dB. |
| 3.6 | Line-stage noise, volume max, AUX shorted, A-weighted | Record. Should be far below the TPA3250 floor (target < 10 µV A-wt, prov.). |
| 3.7 | Line-stage THD at 1 kHz, 2 Vrms | Below the UCA222 floor. If it isn't, investigate before going further. |

## 4. AMP bring-up and stability gate

**Nothing in sections 4.3 onward counts until 4.2 passes.** This is the test that decides whether the
amplifier is hi-fi or merely working.

### 4.1 First power
- Bench PSU 18 V, 500 mA limit, **no load, no input**, volume at minimum.
- [ ] Idle current: record; compare with the TPA3250 datasheet idle figure.
- [ ] TPA_RESET released by the ATtiny; TPA_FAULT high (no fault).
- [ ] Switching frequency on each leg ≈ 450 kHz (R15 = 30K).
- [ ] **No oscillation**: scope each leg to GND and A−B at the J3/J4 pins, 1 µs/div and 10 µs/div.
      Look specifically for activity near the output LC resonance. With 10 µH and 1 µF per leg
      that is ≈ 50 kHz, close to the ≈ 47 kHz common-mode oscillation seen on PCM3250-SPLIT.
      Check **common mode** (each leg to GND, the same phase on both) as well as differential.
- [ ] DC offset at J3/J4, differential: ≤ ±10 mV (prov.).
- [ ] Repeat at 24 V.

### 4.2 Stability (the gate)

Drive the AUX input from the function generator. Output about 2 V p-p differential at the speaker
terminals: low enough to be safe, high enough to see clearly. Repeat on both channels.

| # | Load | Test | Pass (prov.) |
|---|---|---|---|
| 4.2.1 | Open circuit | 1 kHz and 10 kHz square | Overshoot ≤ 20 %; ringing decays within 3 cycles; no sustained oscillation. |
| 4.2.2 | 8 Ω | 1 kHz and 10 kHz square | Overshoot ≤ 15 % |
| 4.2.3 | 4 Ω | 1 kHz and 10 kHz square | Overshoot ≤ 15 % |
| 4.2.4 | 8 Ω ∥ 100 nF, 470 nF, 2 µF | 10 kHz square | No sustained oscillation in any case; record overshoot. |
| 4.2.5 | Open, 8 Ω, 4 Ω | Sine sweep 1–100 kHz (generator + scope A−B) | Open-circuit peak ≤ +3 dB anywhere below 100 kHz; record the peak frequency for each load. |

On interpreting overshoot: as a rough second-order guide, 45 % overshoot means about 28° phase margin,
25 % about 43°, 20 % about 48° and 10 % about 59°. The measured step also includes the input-stage pole
(68K ∥ 47 pF, ≈ 50 kHz) and the output LC filter, so use these figures for comparison between loads and
against PCM3250-SPLIT (no load ≈ 45 %, 8 Ω ≈ 25 %), not as an exact phase margin.

If 4.2.1 fails: **stop**. Don't change the PFFB network (C28/C29/C34/C35 = 1 nF C0G is a deliberate,
measured fix). Record the waveforms and review before changing anything.

### 4.3 Frequency response (after the gate passes)
- [ ] REW sweep 20 Hz–20 kHz through the measurement interface, 1 W equivalent, 8 Ω and 4 Ω:
      within ±0.5 dB (prov.).
- [ ] Open circuit: within +1 dB to 20 kHz (prov.).
- [ ] The difference between the 8 Ω and 4 Ω curves at 20 kHz shows how well PFFB is removing the
      load dependence. Target ≤ 0.3 dB (prov.).

### 4.4 Gain, maximum output and clipping
- [ ] Overall gain AUX → speaker at 1 kHz, volume 0 dB. Record and compare with design.
- [ ] Output at 1 % THD, 1 kHz, one channel driven, PVDD = 24 V from the bench PSU: 8 Ω and 4 Ω.
      Rough expectation ≈ 22 W / 8 Ω and ≈ 40 W / 4 Ω. Measure; don't assume.
- [ ] Clipping recovery: drive 3 dB into clip with a 1 kHz tone burst; no latch-up, no oscillation on
      recovery, no FAULT.

### 4.5 Distortion
| # | Test | Pass (prov.) |
|---|---|---|
| 4.5.1 | THD+N vs level, 1 kHz, 8 Ω and 4 Ω, 100 mW to clip (20 kHz measurement bandwidth) | ≤ 0.01 % at 1 W; ≤ 0.03 % up to half rated power |
| 4.5.2 | THD vs frequency, 20 Hz–20 kHz, at 1 W and 10 W, 4 Ω | ≤ 0.05 % at 10 kHz. This is where PFFB designs usually do worst; the 20 kHz figure needs the measurement interface's low-pass not to interfere. |
| 4.5.3 | CCIF IMD, 19 + 20 kHz 1:1, 1 W, 4 Ω | 1 kHz difference product ≤ −80 dB (prov.) |
| 4.5.4 | Spectrum to 20 kHz at 1 W | Harmonic profile recorded; nothing non-harmonic (idle tones, supply spurs) above −110 dB re 1 W if the floor allows. |

Below about 0.003 % the UCA222 is measuring itself; use the notch analyser at 1 kHz.
Report any figure at the analyser floor as "≤ floor", not as the amplifier's value.

### 4.6 Noise, crosstalk and residuals
- [ ] Output noise, AUX shorted, volume minimum and maximum, A-weighted, 20 kHz BW: ≤ 100 µV (prov.).
      Check this against the TPA3250 datasheet's idle-noise figure.
- [ ] SNR re 1 % THD power: record (≈ 102 dB if the noise target is met at 22 W / 8 Ω).
- [ ] Hum: 50/100 Hz components with AUX shorted and both supplies (bench PSU and the SMPS).
- [ ] Crosstalk L↔R at 1 kHz and 10 kHz, 1 W: ≤ −80 dB / −60 dB (prov.).
- [ ] 450 kHz residual at J3/J4 (scope A−B), 1 W: record for reference.

## 5. Thermal (AMP)
- [ ] 1/8 rated power pink noise into 4 Ω, both channels, 1 h, bench PSU at 24 V. TPA3250 case,
      L1–L4, C45/C46 and R26–R29 (1R Zobel, 6332 metric) temperatures recorded.
      Pass (prov.): TPA3250 case ≤ 80 °C at 25 °C ambient; inductors ≤ 70 °C.
- [ ] Repeat in the intended enclosure if it is enclosed.

## 6. USB audio (needs ESP32 firmware)

| # | Test | Pass |
|---|---|---|
| 6.1 | Enumeration on macOS (use the `log show` predicate) and on Windows 10/11 | Recognised as UAC2 with no driver install; rates 44.1, 48, 88.2, 96 kHz and 16/24-bit offered. |
| 6.2 | Playback at each rate, 1 kHz −1 dBFS, both channels | Correct level and channel order; frequency exact (confirms rate). |
| 6.3 | 24-bit path | A −100 dBFS 1 kHz tone visible in the output spectrum (impossible on a 16-bit path) — limited by the UCA222 floor; use the notch analyser if needed. |
| 6.4 | Asynchronous clocking | 1 h continuous playback at 96 kHz and at 44.1 kHz: no clicks or drop-outs (REW or a listening log). |
| 6.5 | Rate switching 44.1 ↔ 48 ↔ 96 kHz | No clicks or pops at the speaker; ESP_MUTE active during switch; correct MCLK selected each time. |
| 6.6 | Jitter spot check: J-test at 48 kHz (12 kHz tone + LSB toggle at 250 Hz) | No sidebands above the UCA222 floor. A clean result here doesn't prove low jitter (the floor is ≈ −90 dB); it only rules out gross problems. |
| 6.7 | USB-to-analogue noise: USB connected, digital silence, vs USB unplugged | No difference in output noise or hum (checks the ISOUSB211 isolation is doing its job). |
| 6.8 | Hot plug / unplug while playing | No thump; recovers cleanly on replug. |

## 7. System behaviour (all boards, external 24 V SMPS)

| # | Test | Pass (prov.) |
|---|---|---|
| 7.1 | Power-on and power-off transient at the speaker, volume mid, single-shot scope A−B | No audible click on the test speaker; peak ≤ 20 mV. |
| 7.2 | Source switch AUX ↔ USB while playing | No click beyond the signal change itself. |
| 7.3 | Volume change while playing a 1 kHz tone | No zipper noise or clicks audible. |
| 7.4 | SMPS current limit: drive both channels into 4 Ω until the ≈ 3 A limit is reached | Behaviour is graceful: either clean clipping or a defined mute/restart. No repeated thumping from PVDD collapsing and recovering. Record PVDD_SENSE during the event. |
| 7.5 | PVDD_SENSE reading vs actual PVDD (ATtiny) | Within ±2 %. |
| 7.6 | Fault path (optional — risk to the output stage): short J3 through a 0.5 Ω resistor at low level, bench PSU current-limited | TPA_FAULT asserts; ATtiny responds as designed; recovers after removal. |
| 7.7 | 4 h music soak at normal level | No faults, no drift in DC offset, no thermal rise beyond section 5 figures. |

---

## 8. Result states

Record results in `test-results/` (one file per section, with scope captures and REW files).
At the end, state which of these is true, separately:

- [ ] Schematic verified
- [ ] Layout verified (ERC/DRC clean, reviewed)
- [ ] Bench tested — functional (sections 2, 3, 4.1, 6.1–6.2)
- [ ] Bench tested — stability gate passed (4.2)
- [ ] Bench tested — performance meets the (prov.) targets (4.3–4.6)
- [ ] Thermally tested (5)
- [ ] System tested (6, 7)

**"High fidelity" is claimed only when 4.2, 4.3, 4.5 and 4.6 all pass on both channels, into both
8 Ω and 4 Ω.**
