# ESPUSBI2S rev 2 — design notes

Status: **schematic drawn and ERC-checked; footprints created. Not simulated, PCB not updated, nothing bench tested.**
The original working design is preserved in Git commit `74e3b2c` (and the existing `ESPUSBI2S.kicad_pcb` is untouched and now out of step with the schematic).

Files

| File | Content |
|---|---|
| `ESPUSBI2S.kicad_sch` | Stand-alone board: connectors only + the block |
| `USB_AUDIO_UAC2.kicad_sch` | Reusable parent sheet |
| `USB_INTERFACE` / `ESP32_UAC2` / `AUDIO_CLOCK` / `OUTPUT_INTERFACE` `.kicad_sch` | The four functional sheets |
| `ESPUSBI2S.kicad_sym`, `ESPUSBI2S.pretty/` | Project-local symbols and footprints |
| `docs/ESPUSBI2S_rev2_schematic.pdf` | Plot of all six sheets |
| `docs/BOM_rev2.csv` | BOM with MPNs and both population columns |
| `docs/ERC_rev2.rpt` | ERC report |

---

## 1. GPIO mapping, old vs new

Source of truth: the original schematic (netlist of commit `74e3b2c`) and the firmware in `~/Documents/GitHub/ESP32S3I2S`.

| Function | GPIO | WROOM-1U pin (old) | PICO-1 pin (new) | Changed? |
|---|---:|---:|---:|---|
| I2S BCLK | 4 | 4 | 9 | no |
| I2S LRCK | 5 | 5 | 10 | no |
| I2S DATA | 6 | 6 | 11 | no |
| Oscillator select (LOW = 22.5792 MHz) | 7 | 7 | 12 | no |
| I2C SDA (COMM header) | 8 | 12 | 13 | no |
| I2C SCL (COMM header) | 9 | 17 | 14 | no |
| ATtiny status UART TX | 10 | 18 | 15 | no |
| VBUS detect (active HIGH) | 13 | 21 | 18 | no |
| External MCLK input | 15 | 8 | 21 (pad name `XTAL_32K_P`) | no |
| MUTE (active HIGH) | 16 → **35** | 9 | 40 | **yes** |
| F3 | 17 → **36** | 10 | 41 | **yes** |
| F2 | 18 → **37** | 11 | 42 | **yes** |
| F1 | 38 | 31 | 43 | no |
| F0 | 39 | 32 | 44 (pad name `MTCK`) | no |
| USB D− | 19 | 13 | 25 | no |
| USB D+ | 20 | 14 | 26 | no |
| BOOT | 0 | 27 | 5 | no |
| U0TXD / U0RXD | 43 / 44 | 37 / 36 | 49 / 50 | no |
| EN / CHIP_PU | — | 3 | 4 | no |

Three GPIO numbers change (MUTE, F3, F2); everything else is identical. Every PICO-1 pad number was taken from Table 2-1 of the PICO-1 datasheet v1.2, not from the QFN or WROOM numbering.

**Why MUTE/F3/F2 moved to GPIO35/36/37.** The firmware defaults (`Kconfig.projbuild`, `Pinout.MD`) already put them there; the original PCB used GPIO16/17/18 only because GPIO35-37 are taken by the octal PSRAM on its N16R8 module. On the PICO-1-N8R2 (quad PSRAM) GPIO35-37 are free, and they are the better choice:

- Espressif's power-up glitch table lists a ~60 us glitch on GPIO16 and GPIO17 (low) and GPIO18 (low and high). GPIO35-39 are not in that table, so MUTE cannot dip and F2 cannot pulse at power-up.
- The new board then runs the firmware's default pin configuration with no changes.

Consequences: the existing WROOM board keeps needing its 16/17/18 override, and an N8R8 version of the PICO-1 must never be substituted (octal PSRAM takes GPIO33-37). GPIO16/17/18 are now unconnected spares.

Sample-rate code F3..F0 (from firmware, unchanged): 0001 = 44.1 kHz, 0010 = 48 kHz, 0011 = 88.2 kHz, 0100 = 96 kHz, 0000 = inactive/muted.

Connector pin-outs are unchanged: J1 (GND, GND, LRCK, DATA, BCLK, MCLK), J2 (RX, TX, 3V3, F0, F1, F2, F3, MUTE, GND, GND), J3 (GND, +5 V), J5 (GND, D−, D+, CC, CC, VBUS), J6 (GND, SDA, SCL, UART).

---

## 2. Component change summary

| Was | Now | Reason |
|---|---|---|
| ESP32-S3-WROOM-1U-N16R8 | ESP32-S3-PICO-1-N8R2 | requested |
| 74LVC1G157GW + 5PB1102PGGK | ~~Si53307-B-GM~~ → 74LVC1G157GW + LMK1C1102APWR (2026-12-01, §14) | requested; Si53307 not obtainable |
| ASE-series oscillators | ASELJ-E-22.5792MHZ-L-R-T, ASELJ-E-24.576MHZ-L-R-T | requested |
| LD1117S33 (one rail for everything) | AP7361C-33SP-13 (`3V3_MCU`), TPS7A2033PDBVR (`3V3_CLK`), TPS7A2033PDBVR (`3V3_ISO`) | requested |
| — | ISOUSB211DPR, always fitted (bypass option removed 2026-11-30, §13) | requested |
| 100k/100k VBUS divider straight into GPIO13 | ISOUSB211 `V1OK` | see §6 |
| C8 220 µF on 3V3 | removed | 22 µF MLCC specified for the AP7361C output; nothing on the new rail needs the reservoir |
| HandSolder passive footprints | standard 1608 / 2012 / 3216 metric footprints | compact board; same packages |

Additions that were not in the original and not explicitly requested — please confirm or strike:

1. **MUTE pull-up 2k2 to 3V3_MCU** (R40). The original had none, so MUTE was pulled low by the LED during reset, i.e. un-muted. With the LED and its 2k2 fitted the header sits at about 2.6 V in reset; without the LED it is 3.3 V.
2. **10k pull-downs on F0–F3** (R42/44/46/48), so the code is 0000 during reset instead of floating at an LED forward voltage.
3. **499R in U0TXD** (R20), per the Espressif guideline.
4. **22R at each oscillator output** (R24/R26), the `Rs` in Si5330x Fig. 2.2. Marked tune. Kept as source termination into the 74LVC1G157 (§14).
5. ~~**SFOUT strap footprints to GND** (R34/R36, DNP)~~ — removed with the Si53307 (§14).
6. ~~**74LVC1G17** in the non-isolated VBUS detector~~ — removed with the bypass option (§13).

Decisions that differ from the starting values in the brief:

- ~~**MCLK series resistors are 33R, not 22R.** Si5330x Table 2.7 recommends 33R for the 12/18/24 mA LVCMOS settings (0R for 6 mA). The straps select 12 mA (SFOUT = 1,1), which is the setting the datasheet's LVCMOS jitter figures are specified at.~~ Superseded: 22R (§11), Si53307 removed (§14).
- ~~**One shared VDD/2 divider (1k/1k + 100n) biases both CLK0b and CLK1b.** Fig. 2.2 shows one divider per input. A shared, bypassed reference is how the family's own VREF pin is used, but it is a deviation; splitting it costs two resistors and a capacitor.~~ Moot: no differential-input buffer any more (§14).
- **No ferrite bead in VBUS** (TI shows one as optional).
- **USB D+/D− capacitor footprints to ground at the MCU are not provided** (Espressif suggests reserving them; the original board works without).

---

## 3. Population table

One build only: the ISOUSB211 is always fitted. The non-isolated bypass option (Config B) was removed on 2026-11-30 (§13).

| Parts | Function | Fit |
|---|---|---|
| U1 | ISOUSB211DPR | FIT |
| C2, C3 | VBUS1/VCC1 decoupling 4u7, 100n | FIT |
| C4 | V3P3V1 100n | FIT |
| C5–C10 | V1P8V1 2u2/100n/10n ×2 | FIT |
| C11, C12 | VBUS2/V3P3V2/VCC2 100n, 1u | FIT |
| C15–C20 | V1P8V2 10n/100n/2u2 ×2 | FIT |
| U3, C13, C14 | 3V3_ISO regulator, 10u out, 4u7 in | FIT |
| U2, C1, R12 | USBLC6-2SC6, VBUS 100n, VBUS_DET pull-down 100k | FIT |
| everything else | | FIT |

USB VBUS is not connected to the local 5 V rail. GND_USB and GND are joined nowhere on the board.

ISOUSB211 pin configuration (Fig. 8-6, checked pin by pin): VBUS1 + VCC1 = USB VBUS; V3P3V1 = internal LDO output, 100n; V1P8V1 pins 4 and 11 joined, 2u2 + 100n + 10n at each; VBUS2 + V3P3V2 + VCC2 = 3V3_ISO; V1P8V2 pins 25 and 18 joined, same decoupling; CDPENZ1 → V3P3V1 and CDPENZ2 → 3V3_ISO (charging-port advertising off); EQ10/EQ11 → GND_USB, EQ20/EQ21 → GND (no equalisation, short traces); V2OK unused; NC pins open.

---

## 4. Regulator current and thermal calculations

Input taken as 5.25 V worst case, 5.0 V typical.

### 3V3_CLK — TPS7A2033PDBVR (RθJA 187 °C/W, JEDEC board)

| Load | Typ | Max / bound | Source |
|---|---:|---:|---|
| LMK1C1102A (U9) | ~5 mA | 40 mA | Typ is an estimate at 24.576 MHz with ~15 pF per output (C·V·f plus internal); 40 mA is the datasheet max at 100 MHz, 5 pF, 3.3 V |
| 74LVC1G157 (U8) | ~2 mA | 5 mA | C·V·f estimate, one LVCMOS load |
| 2 × ASELJ | 10 mA | 20 mA | 5 typ / 10 max each at 3.3 V |
| Pull-ups / pull-down (R23, R25, R31, R32) | 1 mA | 1 mA | |
| **Total** | **~18 mA** | **~66 mA** | |

- Typical: (5.0 − 3.3) × 0.018 = 0.03 W → +6 °C.
- Upper bound: (5.25 − 3.3) × 0.066 = 0.13 W → +24 °C. Comfortable; the thermal flag that applied to the Si53307 (up to 0.39 W) no longer applies. Still measure the rail current on the first board.
- Capacitors: 10 µF/10 V X7R 2012 derates to roughly 6–7 µF at 3.3 V; the device needs ≥ 0.47 µF effective and accepts up to 200 µF. 4.7 µF/16 V 2012 at 5 V is roughly 3 µF effective against a recommended ≥ 0.47 µF. Check the actual DC-bias curve of the parts bought.

### 3V3_ISO — TPS7A2033PDBVR (config A only)

- Full-speed operation: ≤ 15.3 mA (V3P3V2) + 0.55 mA (VCC2) ≈ 16 mA → 0.03 W, +6 °C.
- If the link ever ran high-speed: 13.5 + 96 = 110 mA → 0.21 W, +40 °C. The ESP32-S3 is full-speed only, so this is not expected.
- ISOUSB211 itself at full speed: about 16 mA from VBUS and 16 mA from 3V3_ISO, roughly 0.14 W, +6 °C at 44 °C/W.

### 3V3_MCU — AP7361C-33SP-13 (θJA 100 °C/W on the datasheet test board)

- ESP32-S3 with the radio never started: datasheet Table 3-8 gives up to about 56 mA at 80 MHz; I did not extract the 240 MHz rows, so I have assumed ≤ 110 mA. LEDs, pull-ups and the buffer add about 6 mA.
- 120 mA: (5.25 − 3.3) × 0.12 = 0.23 W → +23 °C.
- If firmware ever enabled Wi-Fi, peaks of about 350 mA are still inside the 1 A rating.
- Output capacitor 22 µF/16 V X7R 3216 (EMK316BB7226ML-T): expect roughly half at 3.3 V; the regulator needs ≥ 2.2 µF.
- **Flag:** the datasheet does not state in words that the SO-8EP exposed pad is ground. The U-DFN drawing labels it GND and the thermal note refers to vias to the ground plane, so the pad is connected to GND.

---

## 5. Clocking

- Y1 22.5792 MHz → R24 → U8 I0; Y2 24.576 MHz → R26 → U8 I1. U8 is a 74LVC1G157GW 2:1 mux. `CLK_SEL` (GPIO7) drives S: LOW = I0 = 22.5792 MHz, with the R31 10k pull-down. That is the same polarity as the original board, so `AUDIO_OSC_SELECT_INVERT` stays off.
- U8 Y → U9 CLKIN directly (one short on-board load, no series resistor). U9 is an LMK1C1102APWR 1:2 LVCMOS buffer.
- U9 Y0 → R29 22R → ESP32 GPIO15 (external MCLK in). U9 Y1 → R30 22R → J1 pin 6. Outputs are not paralleled. U9 output impedance is 50 Ω typ at 3.3 V, so 22R is a starting value to tune.
- U9 1G is pulled up by R32 10k (always enabled). 1G has an internal 300k pull-down, and 1G low drives both outputs low (not Hi-Z), so R32 must be fitted. U9 pins 5 and 7 are NC on the 1102A. Oscillator OE pins are pulled up with 10k (always running).
- **The 74LVC1G157 is not glitch-free.** Changing S while clocks run can produce a runt pulse on MCLK. Change `CLK_SEL` only with I2S muted. The firmware's existing mute → switch → 500 ms settle → reconfigure sequence is the one used on the original 74LVC1G157 + 5PB1102 board.
- Same TSSOP-8 pinout for U9 (TI SNAS947 Table 5-1; TI states the family is pin-compatible with CDCLVC110x): LMK1C1102PWR, CDCLVC1102PW (2.5/3.3 V only, 85 °C), and the original Renesas 5PB1102PGGK (end-of-life notice; one in stock).
- Test pads: both oscillator outputs (after their series resistor), selected MCLK, CLK_SEL, 3V3_CLK. The pads on the oscillator lines add capacitance to clock nets; keep them small and adjacent in layout, or omit after bring-up.

---

## 6. VBUS detection

GPIO thresholds (PICO-1 datasheet): VIH ≥ 0.75 × VDD, VIL ≤ 0.25 × VDD.

**The original 100k/100k divider is marginal.** It gives 2.5 V at 5.0 V and 2.2 V at 4.4 V, against a VIH of 2.48 V at VDD = 3.3 V. It works on the bench because real thresholds sit near mid-rail, but it is not guaranteed.

`V1OK` (U1 pin 23) drives VBUS_DET directly:
- High only when VBUS1 is above its UVLO (rising threshold 4.0 V, falling 3.6 V per the table) and the side-1 1.8 V rail is up. Push-pull, VOH ≥ V3P3V2 − 0.2 V at 3 mA, powered from 3V3_ISO, which comes up and goes down with 3V3_MCU, so there is no back-feed path.
- When side 1 is unpowered the DD± pins go high-impedance, so the MCU also sees the bus disappear.
- R12 (100k) holds VBUS_DET low while U1 side 2 is unpowered.
- Conclusion: V1OK is suitable and no optocoupler is fitted. **Not specified by TI:** V1OK response time and behaviour during a slow VBUS ramp. Verify attach/detach on the bench.

---

## 7. Footprints and symbols created

| Item | Basis | Notes |
|---|---|---|
| `ESP32-S3-PICO-1_LGA-56-1EP_7x7mm_P0.4mm` | Datasheet Fig. 6-1: e 0.4, b 0.20, L 0.325, EP 4.0 × 4.0 | Lands 0.20 × 0.65 mm with 0.2 mm toe outside the body; 3 × 3 paste windows (62 %); four 0.3 mm ground vias. **Espressif publishes no land pattern in this datasheet — the land extension is my choice.** |
| ~~`Si53307_QFN-16-1EP_3x3mm_P0.5mm_EP1.8x1.8mm`~~ | No longer used (§14); left in the project library | |
| 74LVC1G157GW (U8) | Stock `Package_TO_SOT_SMD:SOT-363_SC-70-6` | Pins per Nexperia datasheet Rev. 7 Table 3; symbol copied from TPA3250PFFB |
| LMK1C1102APWR (U9) | Stock `Package_SO:TSSOP-8_4.4x3mm_P0.65mm` (JEDEC MO-153 AA; TI PW) | Pins per TI SNAS947 Fig. 5-2 / Table 5-1 |
| `Abracon_ASELJ_3.2x2.5mm` | Recommended land pattern: 1.2 × 1.0 pads, 2.2 × 1.6 pitch | Pin 1 OE, 2 GND, 3 OUT, 4 Vdd |
| `ISOUSB211_DP0028A_SSOP-28_7.5x10.3mm_P0.65mm` | TI DP0028A-C02, IPC-7351 standard pattern: 2.0 × 0.45, 9.3 mm row centres | Differs from your existing `Custom:ISOUSB211` (2.0 × 0.40 at 8.93 mm). TI also shows an 8.2 mm-clearance variant with 1.65 mm pads. |
| `TS026650BK100SCRD` | Copied unchanged from your `Custom.pretty` | No longer used on the schematic (switches removed, see §12); left in the project library |
| AP7361C | Stock `Package_SO:Diodes_SO-8EP` | Pins 1 OUT, 2 EN, 4 GND, 8 IN, pad 9 |

Symbols use the manufacturer's pin numbers and names; pins are grouped by function for readable wiring.

---

## 8. ERC

`kicad-cli sch erc --severity-all`: **0 errors, 1 warning.**

- `lib_symbol_mismatch` on J4: the `USB_B` symbol embedded in the original schematic has a numbered shield pin (5) to suit the `Custom:USBC` footprint and so differs from the stock library. Inherited from the original, left as it was, not excluded.

Three things were fixed rather than suppressed during the work: PWR_FLAGs that clashed with the connector's power-output pins, a duplicated net name on the MUTE/F lines (the output sheet now taps those nets instead of passing them through), and a dependency on the global `Custom` symbol library.

A clean ERC says the drawing is consistent. It does not say the hardware works.

---

## 9. Firmware changes needed

None of the application code needs rewriting. Configuration only:

1. Pin configuration: none for the new board - the Kconfig defaults (MUTE 35, F3 36, F2 37, F1 38, F0 39) match it. The existing WROOM board still needs 16/17/18 for MUTE/F3/F2, so keep that as a separate board profile.
2. New board profile for the PICO-1-N8R2: 8 MB quad flash; PSRAM either disabled or configured as 2 MB quad SPI (not octal). Remove the octal-PSRAM pin-conflict guard for this profile, or make it conditional.
3. The radio must never be initialised (LNA_IN is open).
4. VBUS detect, oscillator-select polarity, I2S pins, external-MCLK configuration, UART0 and the ATtiny UART are unchanged.
5. With the new MUTE pull-up the DAC is muted from power-on until firmware drives the pin; the firmware already drives it HIGH first, so behaviour only improves.

Checked against the firmware source: external MCLK via `I2S_CLK_SRC_EXTERNAL` on GPIO15, 32-bit Philips slots, feedback endpoint (FIFO-count method), four sample rates. Whether the feedback is accurate enough for bit-perfect playback over long runs is a firmware measurement, not something the schematic can show.

---

## 10. Outstanding questions and verification tasks

Decisions for you:

1. ~~MUTE/F3/F2 pin choice~~ - decided: GPIO35/36/37 (see section 1).
2. Keep the six additions listed in §2?
3. ~~Shared or separate VDD/2 dividers for CLK0b/CLK1b?~~ Moot (§14).
4. ~~74LVC1G17 detector, or a plain divider, for config B?~~ Moot: config B removed (§13).
5. Keep the five LEDs on a 40 × 30 mm target? (The tactile switches have been removed, see §12.)
6. ISOUSB211 land pattern: TI standard (as drawn) or your existing proven footprint?

To verify before ordering:

7. PICO-1 land pattern against an Espressif reference design or module footprint.
8. AP7361C SO-8EP exposed-pad potential, with Diodes or by continuity on a part.
9. ESP32-S3 240 MHz supply current from Table 3-8.
10. DC-bias curves of the chosen 4.7 µF, 10 µF and 2.2 µF parts.
11. Availability of ASELJ-E-22.5792MHZ-L-R-T; the datasheet lists 24.576 MHz in its jitter table but not 22.5792 MHz explicitly.
12. ISOUSB211 stock is zero in the inventory.

To measure on the first board:

13. 3V3_CLK current and regulator temperature (§4).
14. MCLK edges at the ESP32 pin and at the DAC with R29/R30 = 22R; adjust if overshoot or EMI is a problem. Check MCLK and the DAC output across a `CLK_SEL` change (U8 is not glitch-free, §5).
15. Spur at the unselected oscillator frequency on MCLK (both oscillators run continuously).
16. V1OK timing on attach, detach and host suspend.
17. Enumeration with local power applied before and after USB.
18. MUTE level at the DAC during reset with your XMOS-side input loading.

Layout items carried forward (not started): 90 Ω pair geometry on the JLCPCB stack-up, barrier gap on all four layers under U1 (nothing crosses it except U1), decoupling placement for the 1.8 V pins (TI recommends 1005-metric parts on the top layer without vias; 1608 are drawn), thermal copper for U6 and U7, shield/chassis strategy.

---

## 11. Inventory pass (2026-11-15)

Part fields were edited in place (Value, Footprint, MPN, Description only); wiring and your own edits (J5, R51, R52 removed) are untouched. Because footprints changed, run **Update PCB from Schematic** again.

From stock:

| Value | Refs (count) | Stock part | Package | In stock | Change from previous draft |
|---|---|---|---|---:|---|
| 100n | 20 | MC0603B104K500CT, X7R 50 V | 1608 | 961 | none |
| 10n | C7 C10 C15 C18 C21 (5) | 0805B103K500CT, X7R 50 V | 2012 | 13 | 1608 → 2012 |
| 2u2 | C5 C8 C17 C20 (4) | CL21B225KPFNNNE, X7R 10 V | 2012 | 54 | 1608 → 2012 |
| 1u | C12 C29 C31 C34 C37 (5) | C0805C105K3RACTU, X7R 25 V | 2012 | 87 | 1608 → 2012 |
| 4u7 | C2 C14 C32 (3) | CL21A475KAQNNNE, **X5R** 25 V | 2012 | 37 | X7R → X5R |
| 10u | C13 C23 C25 C33 (4) | TMK316B7106KL-TD, X7R 25 V | 3216 | 43 | 2012 → 3216 |
| 220u | C42 | EEUFR1C221B, Panasonic FR 16 V | 6.3 mm radial | 10 | none |
| 22R | 9 | RK73B1JTTD220J, 5 % | 1608 | 139 | R29/R30 were 33R |
| 10k | 12 | RC0603FR-0710KL | 1608 | 53 | none |
| 1k | R27 R28 | RC0603FR-101KL | 1608 | 99 | none |
| 2k2 | 6 | RC0603JR-072K2L, 5 % | 1608 | 37 | none |
| 1M | R50 | RC0603FR-101ML | 1608 | 90 | none |
| 470R | R20 | ASC0805-470RFT5 | 2012 | 86 | was 499R 1608 |
| 33k / 47k / 100k | R13 / R14 / R12 | MCWR08X3302FTL / RMCF0805FT47K0 / RK73B2ATTE104J | 2012 | 100 / 93 / 44 | 1608 → 2012 |
| Red LED | D1–D5 | Kingbright KP-2012EC | 2012 | 9 | part now named |
| TPS7A2033PDBVR | U3 U7 | — | SOT-23-5 | 6 | none |
| USBLC6-2SC6 | U2 | — | SOT-23-6 | 5 | none |
| 74LVC1G17 | U4 (config B only) | — | SOT-23-5 | 1 | none |

Still to buy: ESP32-S3-PICO-1-N8R2, LMK1C1102APWR (was Si53307-B-GM, §14; U8 74LVC1G157GW is in stock), both ASELJ oscillators, AP7361C-33SP-13, ISOUSB211DPR (stock is 0), EMK316BB7226ML-T (22 µF). JST XH connectors and plain pin headers are not tracked in the inventory.

Points to note:

- **MCLK series resistors are now 22R** (your original starting value, in stock) instead of the 33R Skyworks tabulates for the 12 mA drive setting; there is no SMD 33R in stock. Both are bench-tune values. If the edges ring, 33R is the first thing to try. This supersedes the 33R statements in sections 2 and 5.
- **U0TXD resistor is 470R** rather than Espressif's suggested 499R. The difference is immaterial.
- **4.7 µF parts are X5R, not X7R.** They are regulator-input and VBUS bulk capacitors, where X5R is fine. Effective capacitance at 5 V is roughly half; the TPS7A20 needs 0.47 µF.
- **10 µF moved to 3216 X7R 25 V**, which holds its capacitance at 3.3 V far better than a 2012 part. This improves the regulator-output margins in section 4.
- **ISOUSB211 1.8 V decoupling is now 2012 for the 2.2 µF and 10 nF** (100 nF stays 1608). TI recommends the smallest practical parts placed on the top layer without vias, so this makes placement around pins 3/4, 11/12, 17/18 and 25/26 harder. Put the 100 nF closest to each pin.
- **0R links are KOA RK73Z2ATTD, 2012, from stock (64 held, 16 positions)**, changed from the 1608 RC0603JR-070RL in the brief at your request. This applies to the USB path links, the ground bridge, the VBUS_DET source links and the SFOUT straps. The larger pads add a little stub capacitance on D+/D-, which is harmless at full speed.
- **22 µF stays as the agreed EMK316BB7226ML-T.** In stock you have GRM21BR61A226ME51K (22 µF X5R 10 V, 2012, 39 pcs), or two TMK316B7106KL-TD in parallel would do the job from stock.
- **The red LEDs will be dim.** KP-2012EC is specified at 20 mA; with 2k2 it runs at about 0.6 mA. Lower the LED resistors only on the F lines if you want more light; on MUTE the 2k2 values set the reset-state level.

## 12. RESET and BOOT switches removed

SW1 (RESET) and SW2 (BOOT) are deleted to save board area (2 × 6 × 6 mm tactile switches).

- **BOOT** is now J7, a 2-pin 2.54 mm header between GPIO0 and GND (same net as TP5). Fit a shunt, apply power, and the chip starts in ROM download mode; flash over USB, remove the shunt, power-cycle.
- **RESET** is a power cycle. The CHIP_PU network (R16 10k, C31 1u) is unchanged and TP4 remains on CHIP_PU, so it can still be shorted to GND on the bench.
- A blank chip needs no jumper: the ROM enables USB Serial/JTAG and esptool enters download mode over USB.
- In the isolated build the ESP is powered from the local 5 V input, so "power cycle" means that supply, not the USB cable.
- GPIO0 keeps its 10k pull-up (R17). J7 must not be left shunted in normal use.
- No firmware change. Not bench tested.

## 13. Bypass option removed — ISOUSB211 always fitted (2026-11-30)

The board is now isolated-only. Schematic changes (pre-change copy: `ESPUSBI2S-backups/before-isousb-only-cleanup-2026-11-30.zip`):

- R5–R10 (0R bypass links and GND_USB ↔ GND bridge) and TP1/TP2 had already been deleted in the working copy before this pass.
- Deleted the non-isolated VBUS detector: R13 33k, R14 47k, C21 10n, U4 74LVC1G17, C22 100n, R15 0R, their ground symbols and the `74xGxx:74LVC1G17` cached symbol.
- Deleted the config-select 0R links R1, R2 (USBLC6 → UD±), R3, R4 (DD± → MCU) and R11 (V1OK → VBUS_DET); each replaced by a direct wire. No 0R stubs remain on D+/D−.
- `3V3_MCU` is no longer used on USB_INTERFACE (it fed only U4/C22): its hierarchical label, the matching sheet pin on `USB_AUDIO_UAC2` and the parent label stub are removed.
- "A only" / "B only" `Config` fields removed from all parts; config A/B notes on the root, block and USB sheets rewritten; GND_USB symbol description updated in the sheets and in `ESPUSBI2S.kicad_sym`.
- Netlist compared before/after: the only connectivity changes are the five links becoming direct connections and the removed parts. ERC: 0 errors, 1 warning (the existing J4 `USB_B` lib_symbol_mismatch).
- The §11 inventory rows for U4, R13/R14 and C21 no longer apply. The 74LVC1G17 in stock is free again.

**PCB not updated.** `ESPUSBI2S.kicad_pcb` still has R1–R11, R13–R15, U4, C21, C22 and some routing through them. Run Update PCB from Schematic and reroute the USB pairs through the gaps the removed links leave. `docs/ESPUSBI2S_rev2_schematic.pdf`, `BOM_rev2.csv` and `ERC_rev2.rpt` predate this change.

## 14. Si53307 replaced by 74LVC1G157 + LMK1C1102A (2026-12-01)

The Si53307-B-GM could not be bought. The clock block now uses the original board's arrangement: a 2:1 mux followed by a 1:2 fan-out buffer. The 5PB1102PGGK is under a Renesas end-of-life notice, so U9 is the TI LMK1C1102APWR in the same TSSOP-8 pinout. Mouser UK showed 528 in stock on 2026-12-01, while the LMK1C1102PWR was not due until 14 December. Pre-change copy: `ESPUSBI2S-backups/before-clock-buffer-swap-2026-12-01.zip`.

- U8 is now a 74LVC1G157GW (SOT363). It keeps U8's UUID, so Update PCB from Schematic treats it as a footprint change. U9 LMK1C1102APWR is new.
- Removed (Si53307 only): C34 1u, C40 100n, R27/R28 1k (VDD/2 bias), R33–R36 0R (SFOUT straps), and their ground symbols.
- Reused: C35 100n at U8 VCC; C36 100n + C37 1u at U9 VDD; R29/R30 22R at the U9 outputs; R31 10k `CLK_SEL` pull-down; R32 10k, now the U9 1G pull-up.
- The `MCLK_ESP`, `MCLK_DAC` and `CLK_SEL` hierarchical labels were moved on the sheet but keep their names and UUIDs. The parent sheet is unchanged.
- New symbols in `ESPUSBI2S.kicad_sym`: `74LVC1G157` (copied from TPA3250PFFB) and `LMK1C1102A` (from TI SNAS947). The `Si53307-B-GM` symbol and footprint are left in the project libraries.
- Netlist checked after the change: Y1→R24→U8.3 (I0), Y2→R26→U8.1 (I1), CLK_SEL→U8.6 (S) + R31, U8.4 (Y)→U9.1 (CLKIN), R32→U9.2 (1G), U9.3 (Y0)→R29→MCLK_ESP, U9.8 (Y1)→R30→MCLK_DAC, U8.5/U9.6 on 3V3_CLK, U8.2/U9.4 on GND, U9.5/U9.7 unconnected. ERC: 0 errors, 1 warning (the existing J4 `USB_B` lib_symbol_mismatch).
- 3V3_CLK load falls from ~82 mA typ to an estimated ~18 mA (§4).

**PCB not updated.** `ESPUSBI2S.kicad_pcb` still has the Si53307 footprint at U8 and C34, C40, R27, R28, R33–R36, plus traces on the old U8 Q0/Q1/OE nets and on 3V3_CLK. Run Update PCB from Schematic, then place U8 (SOT363) and U9 (TSSOP-8) and reroute the clock block. `docs/ESPUSBI2S_rev2_schematic.pdf`, `BOM_rev2.csv` and `ERC_rev2.rpt` predate this change.

Not bench tested.

## 15. Manufacturer fields from inventory (2026-12-01)

Every fitted part now has `Manufacturer_Name` and `Manufacturer_Part_Number` fields, matched against the inventory. The existing `MPN` field was kept and set to the same value. Pre-change copy: `ESPUSBI2S-backups/before-mfr-fields-2026-12-01-1911.zip`. Netlist unchanged; ERC unchanged (J4 `USB_B` warning only).

Changed from the earlier drafts:

- **U1 → ISOUSB211DPRQ1** (2 on order). This is the automotive-qualified grade of the ISOUSB211DPR, in the same DP SSOP-28 package with the same pinout. The value is changed too, and the symbol is unchanged.
- **C24 → Murata GRM31CZ71C226ME15L** (22 µF, 16 V, X7R, 3216 metric; 2 in stock). This replaces EMK316BB7226ML-T, which is not in stock and has the same rating.
- **J1 / J3:** JST B6B-XH-A(LF)(SN) / B2B-XH-A(LF)(SN) (not in inventory). **J4:** Same Sky UJ2-B-HR-G-TH (1 in stock). Its land pattern was not checked against the Same Sky datasheet; the footprint is the standard USB-B pattern.
- J2, J6 and J7 are left generic (2.54 mm header strip).

Still to buy: AP7361C-33SP-13, JST XH headers (unless held untracked), header strip. On order: ESP32-S3-PICO-1-N8R2, ISOUSB211DPRQ1, LMK1C1102APWR, both ASELJ oscillators.

Run Update PCB from Schematic to carry the fields and the U1 value onto the board.
