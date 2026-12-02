# Film capacitor review: PET vs polypropylene

Started 2026-11-26. Scope so far: **DAC projects**. Amplifiers and preamps are not done yet.

## Method

- Exported each project's netlist with kicad-cli, then took every capacitor with a film footprint (`C_Rect…`, `FKS2/FKP2/MKS2/MKP2`) or a film MPN.
- Most schematics give **no dielectric or MPN**. Almost all leaded film stock in the inventory is KEMET R82 or WIMA MKS2 (PET), so these are assumed PET unless the board says otherwise. **Confirm what is actually fitted.**
- **How much a cap can contribute** depends on how much signal voltage it carries *and* how much of the circuit's current or impedance it accounts for. A cap across a feedback resistor contributes in proportion to ωRC: about 1 % of the feedback admittance at 1 kHz means its own nonlinearity is diluted about 40 dB at 1 kHz, but only about 13–20 dB at 10–20 kHz.

## Results

### MegaDAC (dual PCM1794, mono mode): `~/Documents/GitHub/MegaDAC`

This is TI's datasheet topology: I/V 820 Ω ∥ 2.2 nF, then a differential stage of 360 Ω with 2.7 nF.

| Refs | Value | Role | Voltage across the cap | Share at 1 kHz / 20 kHz | Verdict |
|---|---|---|---|---|---|
| C19, C39, C42, C49 (L), C21, C40, C43, C54 (R) | 2.2 nF | Across the I/V feedback resistor (IOUT → LM4562 output); pole at 88 kHz | Full I/V swing: about 2.3 Vrms AC on about +5 V DC (PCM1794 bipolar-zero current × 820 Ω) | ωRC = 1.1 % / 23 % | **Replace with PP or C0G when convenient** |
| C52, C53 (L), C57, C58 (R) | 2.7 nF | Across the 360 Ω feedback of the differential stage; pole at 164 kHz | Full output swing | 0.6 % / 12 % | Replace when convenient |
| C50, C51 (L), C55, C56 (R) | 2.7 nF | Non-inverting input to GND (filter leg), 180 Ω source | About half the I/V swing | 0.3 % / 6 % | Lowest priority, but swap with the rest |

- **Effect:** at 1 kHz it is almost certainly too small to measure, even with the twin-T notch. Any effect would show at 5–20 kHz.
- These are the circuit's frequency-setting caps, carrying full signal and +5 V DC. In a reference DAC, polypropylene or C0G is the textbook choice, and it is cheap.
- **Like-for-like part:** WIMA **FKP2** (polypropylene film/foil, 5 mm pitch) at 2.2 nF and 2.7 nF fits the existing `C_Rect_L7.2mm_W2.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2` footprint directly.
- **Count:** 8 × 2.2 nF and 8 × 2.7 nF.
- **Not in stock as leaded PP.** You have 2.2 nF and 2.7 nF C0G only in 2012 metric SMD, which does not fit the 5 mm through-hole footprint.

### SinglePCM1794-Reference: `~/Documents/GitHub/SinglePCM1794-Reference`

The same topology with different resistors: I/V 750 Ω ∥ 2.2 nF (pole at 96 kHz); differential stage 560/270 Ω with 2.7 nF.

| Refs | Value | Role | Verdict |
|---|---|---|---|
| C19, C39, C42, C49 | 2.2 nF | Across the I/V feedback; full I/V swing plus DC | Replace with FKP2 when convenient |
| C52, C53 | 2.7 nF | Across the 270 Ω differential feedback | Replace when convenient |
| C50, C51 | 2.7 nF | Filter leg to GND | Lowest priority |

Count: 4 × 2.2 nF and 4 × 2.7 nF.

### ESPSnapDAC (PCM5102A): `~/Documents/GitHub/ESPSnapDAC`

| Refs | Value | Role | Verdict |
|---|---|---|---|
| C25, C26 | 2.7 nF | Datasheet output RC (470 Ω series, cap to GND, pole at 125 kHz) at J5. Full output voltage, but only 0.8 % of the impedance at 1 kHz | Keep. Use C0G if the board is ever re-spun; the PCM5102A's own THD dominates |

### PCM2706Bench / PCM2706TestAmp

| Refs | Value | Role | Verdict |
|---|---|---|---|
| C15, C17 | 22 nF | Series RC (16 Ω) from VOUT to GND: an output snubber/load. Its current does not pass through the signal path | Keep |

The 10 µF electrolytic output coupling caps (C21, C22) into the 10 k pot give a corner of 1.6 Hz, so there is little AC voltage across them. Fine for a bench source.

### Checked, nothing to change

- **PCM1704 (this board):** the I/V caps are C0G (GCM1885 47 pF, GCM2165 2.2 nF). The electrolytics sit on the DC REF/SERVO/BPO nodes as the datasheet requires. No PET.
- **2706ES9033:** no film caps. The X7R/X5R parts are on the charge-pump and reference pins, not the signal path.
- **BenchDAC:** the only film cap is the 15 mm X2 snubber on the transformer (PP already).
- **"PCM3128" folder:** this is actually a TPA3128 amplifier (bootstrap and input-coupling caps), so it belongs in the amplifier pass.

## Amplifiers, preamps and Class-D (added 2026-11-26)

**Coupling caps:** the fraction of signal across the cap is *x*/√(1 + *x*²), with *x* = *f*<sub>c</sub>/*f*. At 20 Hz that gives:

| Corner *f*<sub>c</sub> | Signal across the cap at 20 Hz |
|---|---|
| 1.5 Hz | 7 % |
| 3.3 Hz | 16 % |
| 6.9 Hz | 33 % |
| 16 Hz | 62 % |

For a coupling cap, **a bigger PET cap fixes it as well as polypropylene does**, because the voltage across it falls. Polypropylene only matters where the cap sets a filter response.

### Priority 1: filter or output-filter caps carrying the full signal (use PP or C0G)

| Project | Refs | Value | Role | Notes |
|---|---|---|---|---|
| SubController | C11, C12, C13, C14, C16, C56 | 220n FILM | Sallen-Key low-pass crossover (15k / 4k27 + 20k ganged pot) | Sub frequencies put most of the signal across these caps, and they set the crossover Q and frequency. Use **PP**. Dielectric not specified yet |
| SubController | C29–C32 | 220n FILM | Subsonic high-pass (10k2–34k) | Same: PP |
| SubController | C24 | 220n FILM | Phase all-pass (50k pot) | Same: PP |
| TAS5806M | C603, C604, C609, C610 | 680n, **R82DC3680Z360J (PET)** | Class-D LC output-filter caps, each leg to GND | Full audio voltage plus switching ripple at several hundred kHz. PET's loss rises at high frequency, which means heating and filter nonlinearity. **PP strongly preferred** (as TPA3126 already uses ECW-FE). A 680 nF PP part in 5 mm pitch is hard to find, so this may need a footprint change. Check the cap's ripple-current/AC rating at the PWM frequency |
| TPA3220 | C28, C29, C34, C35 | 1µF, 5 mm film | Class-D LC output-filter caps to GND | Dielectric not recorded. **Confirm PP**; if it's R82 PET, same concern as TAS5806M |
| TPA3250-SPLIT-2, TPA3250PFFB, PCM3250-SPLIT(-AMP), GitHub TPA3250 | C7–C10 / C37–C40 | 1µF, 15 mm (FKS3/FKP3) | Class-D LC output-filter caps | The footprint takes PET (MKS4/FKS3) or PP (MKP4/FKP3). **Confirm PP is fitted** |
| 7377new DiscreteClassD | C15, C115 | 330n | Differential BTL output-filter cap across the speaker | The schematic note says "Low-loss C0G / SMD film only", but the footprint is a 5 mm leaded film box. Pick PP (not MKS2/R82) to match the note |
| CoolCubeLM1875 | C77 | 1µF* | With R13 (10K* to GND), a 16 Hz high-pass at the crossover input | A filter position (62 % of the signal across it at 20 Hz). Use PP, or confirm the 16 Hz roll-off is intended |

### Priority 2: coupling caps with a corner of about 6–7 Hz (about 33 % of the signal across them at 20 Hz)

| Project | Refs | Value | Load | *f*<sub>c</sub> | Suggestion |
|---|---|---|---|---|---|
| GainClone, GainClone1195 | C3, C8 | "1uF/2.2uF" | 22K (+1K) to the LM3886 input | 6.9 Hz with 1 µF; 3.1 Hz with 2.2 µF | **Fit 2.2 µF**: the 7.2 × 7.2 mm footprint already allows it |
| PassiveVolume | C3, C4 | 2.2µF | 1K + 10K log pot ≈ 11K | 6.6 Hz | Upsize to 4.7 µF PET if the body fits, or change the topology. A 2.2 µF PP part won't fit 5 mm pitch |
| MOSFETAmp | C3 | 1µF | 1K + 22K | 6.9 Hz | Upsize to 2.2 µF if the body fits (the footprint is W5.5) |
| MOSFETAmp2 | C1, C2 | 1µF | 1K + 22K | 6.9 Hz | Same |
| TO220-DISCRETE | C1 | 1µF | 1K + 22K | 6.9 Hz | Same |
| CoolCubeLM1875 | C39, C61 | 1µF | 1K + 22K | 6.9 Hz | Same |
| TPA3250 PGAINPUT (SPLIT-2, PCM3250 variants) | C42, C43 | 2.2µF | 10K into the next stage | ≤ 7.2 Hz (depends on what follows the 10K) | Check the load |

**Class-D input coupling** (TPA3126/3126Single C1–C6, TPA3220 C1–C6, BluetoothClassD C5/C8/C10/C11, BluetoothClassD-2 C21–C25, TPA3128 C25/C28, TPA3250 C17–C23): 1 µF into an input impedance that depends on the gain setting, roughly 9–60k on the TPA31xx parts, which gives corners of about 3–18 Hz. **Leave as is.** The amplifier's own THD is far above anything these caps add. Check the bass roll-off at the gain you use.

### Keep as is: corner ≤ 3.5 Hz

- GainClone INPUTVOL C21, C22: 2.2µF / 47K, 1.5 Hz.
- GainClone1195 INPUTVOL C43–C50: 1µF / 100K, 1.6 Hz.
- ClassA C1: 2.2µF / 22K, 3.3 Hz. Note there is about 20 V DC across it (it biases to VREF_20V); 63 V is fine.
- ClassA2 C1: 2.2µF / 47k, 1.5 Hz.
- DarlingtonAmp and DarlingtonAmpDual C1: 2.2µF / 22K, 3.3 Hz.
- SubAmp (GitHub) C1, C2: 2.2µF / 22K, 3.3 Hz. C16: 2.2µF / 47K, 1.5 Hz.
- CoolCube-v3:
  - C2–C5: 1µF / 100K into TDA7396, 1.6 Hz.
  - C55: into a high-impedance filter input, about 1.6 Hz.
  - C52: into the LM1971 input. This depends on the LM1971's input resistance; check the datasheet.
- TPA3250 PGAINPUT C21, C22: 1µF / 47K, 3.4 Hz.
- TPA3250PFFB C111, C112: 1µF / 100K.
- DiscreteClassD C40, C45: 1µF / 51K, 3.1 Hz. Their Requirement field still says "select actual 220n film MPN", which no longer matches the 1 µF value.

### No action: the role makes the dielectric irrelevant

- **Zobel:** GainClone and GainClone1195 C1/C10; ClassA C3; ClassA2 C10; DarlingtonAmp(Dual) C5; MOSFETAmp C8; MOSFETAmp2 C104/C204; CoolCubeLM1875 C5/C11; SubAmp C7/C12. The cap's current flows into the low-impedance output, not the signal path.
- **Supply bypass:** ClassA2 C12/C14; DarlingtonAmp(Dual) C7/C9; MOSFETAmp C6/C7; MOSFETAmp2 C107/C108/C207/C208; PreReg2 C49/C50.
- **Bias-spreader or driver-base bypass:** ClassA2 C7; MOSFETAmp C10; MOSFETAmp2 C103/C203; SubAmp (Kicadprojects) C11.
- **Reference or ground-lift:** DarlingtonAmp(Dual) C10 (IREF); MOSFETAmp C4; SubAmp C10.
- **Detector or timing:** InputSwitch C24/C44; GainClone1195 C12.
- **Bootstrap and AC ground:** TPA3128 C17–C20 and C26/C27.
- **Mains X caps:** already PP.

## Decisions (2026-11-26)

| Project | Status / fitted part | Outcome |
|---|---|---|
| MegaDAC (dual PCM1794) | Built | **Respin**: I/V and filter caps to C0G SMD, resistors to thin-film SMD |
| SinglePCM1794-Reference | Built | **Respin**, same as MegaDAC |
| ESPSnapDAC | Built | Keep (fidelity not critical) |
| PCM2706Bench / TestAmp | Built | Keep |
| SubController | Never built | Ignore |
| TAS5806M | Ideas phase | Revisit at design time: PP output-filter caps |
| TPA3220 | Never built | Ignore |
| TPA3250 boards | Output filter: **Panasonic ECW-F2105JA** | OK. Metallized PP, 1 µF / 250 V, 15 mm pitch, 18.1 × 8.5 mm body, matching the FKS3/FKP3 footprint |
| TPA3126 | Output filter: **Panasonic ECW-FE2W684J** | OK. Metallized PP, 680 nF / 450 V, 15 mm pitch. RS lists it as being discontinued, while DigiKey still shows stock; for a future build, ECW-FE2W684JA is listed as the close equivalent |
| 7377new / DiscreteClassD | Never built | Ignore |
| CoolCubeLM1875 | Built | Keep (fidelity not critical) |
| MOSFETAmp | C3 fitted as **2.2 µF WIMA MKS2C042201K00KSSD** | OK. With 1K + 22K the corner is 3.1 Hz (15 % across the cap at 20 Hz). The schematic still says 1uF, so update it to match the build |

## TPA3250PFFB re-check (2026-11-26)

Checked against the TI TPA3250 datasheet (SLASE99A), the TPA3250D2EVM user's guide (SLVUAM9) and the PFFB application note (SLAA788A).

- **TPA3250 facts:** R<sub>IN</sub> = 24 kΩ, inverting gain 20 dB.
- **PWM frequency:** R15 = 30K sets the nominal 450 kHz.
- **Supply:** PVDD is 24 V, so each output leg idles at about 12 V DC.

| Item | Board | TI reference | Verdict |
|---|---|---|---|
| Output LC caps C37–C40 | 1 µF ECW-F2105JA (PP) | 1 µF; the EVM uses KEMET PHE426 PP film, 250 V | OK |
| L1–L4 | 10 µH | 10 µH | OK |
| R_in R9–R12 / R_fb R16–R19 | 2K7 / 18K | 2.7 kΩ / 18 kΩ | OK |
| C_fb_in C24–C27 | 220 pF | 220 pF | OK, provided it is **C0G**: these sit in the feedback path with full output swing plus 12 V DC |
| **C_fb_out C28, C29, C34, C35** | **1 nF** | **220 pF for TPA3250 at 450 kHz.** 1 nF is TI's value for TPA3245/TPA3251 at 600 kHz | **Deliberate:** changed from 220 pF to 1 nF to cure a PFFB oscillation seen on the bench. Keep it. Must be C0G |
| R_fb_gnd R20–R23 | 2K | 2 kΩ | OK |
| Zobel C47, C48, C50, C51 + R26–R29 | 220 nF (3216 metric, dielectric not recorded) + 1R (6332 metric) | 220 nF + 1 Ω | Use **C0G**: each cap sits at about 12 V DC plus the output swing, and X7R would lose much of its capacitance at that bias and add loss. The inventory has 10 × Murata GRM31C5C1H224JE02L (220 nF C0G, 50 V, 3216 metric). The 1R in 6332 metric is fine |
| Output-to-GND caps C41–C44 | 1 nF, 2012 metric | The EVM uses 1 nF C0G, 50 V | OK if C0G (inventory 1 nF in 2012 metric is C0G) |
| **Input coupling C1, C2** | 2.2 µF (maximum that fits) into R1/R3 to the virtual ground of inverting stages U1A/U2A | — | **Changed 2026-11-26** (schematic only): R1, R3 10K → **15K** (Susumu RR1220P-153-D thin film, in stock); R5, R7 22K → **33K** (in stock); C10, C12 150 pF → **100 pF C0G** (Samsung CL21C101JBANNNC, in stock). The gain stays at exactly 2.2 and the HF pole at exactly 48.2 kHz (same RC). Corner 7.2 → **4.8 Hz** (34 % → 23 % across the cap at 20 Hz). This stage's noise rises by about 2 dB. **The PCB is not yet updated from the schematic.** Backup: `backups/AMP.before-input-RC-2026-11-26.kicad_sch` |
| TPA3250 input caps C20–C23 | 1 µF into R<sub>IN</sub> 24 kΩ, inside the PFFB loop | — | Corner 6.6 Hz. The loop gain is low (β = 2.7/20.7, so Aβ ≈ 1.3), so it barely corrects the cap. 2.2 µF would halve the voltage across it if the footprint body allows. Low priority on a Class-D board |
| C111, C112 | 1 µF into NJW1195 100K | — | 1.6 Hz, OK |

### Inventory note

Item 414, "220nF Film", KEMET R82DC3220Z360J, is entered with value 22 nF. In KEMET's code, 3220 is 220 nF. Correct the value field before using it, for example in SubController.
