# TPA3126 fab-readiness review, 18 Nov 2026

**Commit reviewed:** `1264dd3`, "TPA3126 Rev C: update notes and part fields, add fab review brief" (on top of `a67670d`). The working tree matched HEAD for every design file. The `.kicad_pcb` last changed in `a67670d`; `1264dd3` touched the schematics only.
**Tool:** kicad-cli 10.0.5.
**Method:** read-only. ERC, DRC with schematic parity, the netlist and the BOM were exported here. Gerber and drill files went to a scratch folder outside the repo. Connectivity, pad nets, placement and copper were checked by parsing the netlist and the `.kicad_pcb`. No design file was modified.

Every finding is marked **[verified]** (checked against a file, tool output or datasheet) or **[suspected]** (inferred; needs confirmation).

---

## 0. Re-check, 18 Nov 2026 (working tree as of 17:14, uncommitted)

This section supersedes the verdict in §1. The rest of the report is the original review and is left as written.

**Verdict: READY**, subject to choosing the inner copper weight on the JLCPCB order (see B1).

| Item | Status | Evidence |
|---|---|---|
| **B1** PVDD feed | **Resolved [verified]** | See below. |
| **B2** 1 µF MPNs | **Resolved [verified]** | See below. |
| S1 Buck C46 placement | Accepted by owner | Same layout ran fine on board rev 1. Placement unchanged. |
| S2 C28 under HS1 | Accepted by owner | Clearance measured on the physical heatsink. |
| S3 ERC GND power flag | Open | ERC still has 1 error: `power_pin_not_driven`, #PWR01 (GND, Power sheet). |
| S4 DRC errors | Open | Courtyard overlap IC2/IC3; starved thermal U2 pad 20 (1 spoke of 2). Unchanged after zone refill. |
| S5 HS1 stripped footprint | Open | `lib_footprint_mismatch` on HS1 is still reported. |
| S6 Power-entry placement | Open | D4, C43, D5 and R37 are not moved (C43 moved 0.4 mm). |
| S7 BOM | Partly resolved | R12–R15 now have primary Susumu RR1220P (thin film) with Stackpole RMCF as the alternative, matching the project convention. Still open: J1, J4 and JP1 have no MPN; R21, R26 and R39 have `660-` in `Manufacturer_Part_Number`. |
| Six blank MPNs (C29, C46, C48, R23, R24, R27) | Filled | Schematic parity now 0 warnings. One detail is below. |
| Notes: silk "TDA3126", D4 note "Q1A" | Open | Both still present. |

**B1 detail.** I refilled the zones on a scratch copy; the DRC result was the same as on the saved board.
- PVDD now runs as In2.Cu pours (priorities 17 and 18), plus F.Cu/In2 pours beside U1, with 18 vias (1.0/0.5 mm).
- A raster flood fill of the In2 PVDD copper gives one connected region. It reaches C47, C36, C35 and all 18 vias.
- **Width:**
  - C47 → C36 leg: tapers from 5.6 mm to 3.1 mm. The 3.1 mm section is about 4 mm long, at x 191.6–195.6 near C47.
  - C36 → C35 leg: 3.4–4.6 mm.
- **Into U1:** the vias land in F.Cu PVDD pours. These meet the pin pours (U1 pins 17–19 and 31–32) along shared edges 1.4 mm and 1.5 mm long. That joint has negligible length. DRC reports 0 unconnected.
- **Estimated resistance** (sheet resistance × squares): about 9 mΩ C47 → upper vias and about 15 mΩ → lower vias at 0.5 oz. Half that at 1 oz. Previously about 72 mΩ.
- **Copper weight:** the KiCad stack-up says 35 µm inner, but JLCPCB uses what is selected on the order page.
  - At 1 oz, the 3.1 mm neck is good for about 3.7 A by IPC-2221 (internal, 20 °C rise).
  - At 0.5 oz it is about 2.2 A, which still covers the about 1.8 A full-power draw but not the brief's 3 A target. IPC-2221 internal figures are conservative.
  - Recommendation: select 1 oz inner if the price difference is small.

**B2 detail.**
- C4, C8, C9, C41 and C42 now have Samsung `CL31B105KBHNFNE` (1 µF, 50 V, X7R, 3216 metric) in `Manufacturer_Part_Number`. No `MCMHR` part number remains anywhere in the schematic.
- C41 and C42 have no `MPN` (alternative) field. That is harmless.

**R23/R27 detail [verified].** Both are `RK73B2ATTE104J`. RK73B is KOA's general-purpose ±5 % series; my table asked for 1 %.
- **R23 (buck feedback top):** worst-case 5V_PRE becomes 0.609 V × (1 + 105k/13.56k) ≈ **5.32 V**. That is still within the TLV1117LV's 5.5 V recommended maximum and the TPS7A20's 6.0 V, but the margin to the TLV1117LV falls from 0.36 V to about 0.18 V. `RK73H2ATTD1003F` (1 %) would restore it.
- **R27 (PVDD sense):** 5 % only affects the accuracy of the reading.
- R24 `RK73H2ATTD1372F` (13k7, 1 %) and C29/C46/C48 `C1206C104K5RACTU` (100 nF, 50 V X7R) are fine.

**Tools (re-check):** ERC 28 (1 error, 27 warnings); DRC 11 (2 errors, 9 warnings); 0 unconnected; 0 parity issues. Re-check reports: `erc-recheck.json`, `drc-recheck.json`. `erc.json`, `drc.json`, `netlist.xml` and `bom.csv` are from the original review.

---

## 1. Verdict

**READY AFTER FIXES.**

The schematic is electrically correct against the brief:
- The power entry matches §7 net for net.
- The firmware contract matches in both the schematic and the PCB pad nets.
- PLIMIT goes only to GVDD.
- PCM5122 is in I2C mode at 0x4C with SCK grounded.
- L2/L3 windings, bootstraps and polarities are correct.

The board has 0 unconnected items, and all seven first-board lessons are addressed in copper.

Two things should change before ordering:
1. **PVDD feed to the amplifier.** It runs on a 1.0 mm **inner-layer** track for about 45–72 mm. That is not adequate for the brief's 3 A, especially at JLCPCB's default 0.5 oz inner copper.
2. **Wrong MPN on five 1 µF 3216 metric parts.** Their primary MPN is a radial THT electrolytic, so a parts order taken from the BOM would be wrong.

ERC (1 error) and DRC (2 errors) are not yet clean. All three are trivial, and none is a hardware fault.

---

## 2. Blocking (must change before ordering)

### B1. PVDD to U1 runs on a 1.0 mm In2.Cu track [verified geometry; current capacity suspected, depends on the inner copper ordered]

- **Layer / net:** In2.Cu, `/PVDD`.
- **Evidence (track segments in `TPA3126.kicad_pcb`):**
  - C47 + (194.69, 93.27) → (171.90, 93.27): 22.8 mm, 1.0 mm wide, In2.Cu.
  - (171.90, 93.27) → (158.24, 106.93): 19.3 mm, then to C36 + (155.40, 106.93): 2.8 mm, 1.0 mm, In2.Cu.
  - C36 + → C35 + (155.45, 135.89): 28.9 mm, 1.0 mm, In2.Cu. This feeds U1 pins 17–19.
  - There are no PVDD vias. The In2 track joins the F.Cu copper only at the THT electrolytic pads (C47, C36, C35).
- **Why it matters:**
  - Every amplifier ampere goes through this track. U1 has no other PVDD path from Q2/C47.
  - The brief's target is about 3 A peak. Continuous 2 × 15 W into 4 Ω draws about 1.8 A from 19 V.
  - The stack-up in the file declares 35 µm inner copper. JLCPCB's standard 4-layer order defaults to 0.5 oz (about 17 µm) on the inner layers [suspected: confirm on the order page].
  - **At 0.5 oz:** about 1 mΩ per mm, so roughly 45 mΩ from C47 to C36 and about 72 mΩ to the pins 17–19 side. That is about 0.13 V drop and 0.23 W of heating at 1.8 A. IPC-2221 internal-layer ampacity for a 1 mm × 0.5 oz track is about 1.0 A at a 20 °C rise.
  - **At 1 oz:** about 1.6 A at a 20 °C rise.
  - Either way it is below the 3 A target.
- **Suggested fix (one of):**
  - Replace the In2 track with a **PVDD copper pour on In2**. In2 only carries 3V3-ESP, AVDD, I2S and IO33 traces, so there is room. This also matches the AGENTS default of "L3 = power distribution".
  - Or widen the track to ≥3 mm, and order 1 oz inner copper.

  In both cases, stitch PVDD between F.Cu and In2 with several vias near C47, C36 and C35 rather than relying on one THT pad at each end.

### B2. BOM: five 1 µF 3216 metric capacitors carry the MPN of a radial THT electrolytic [verified]

- **Refs:** C4, C8, C9, C41, C42. Footprint `C_1206_3216Metric` (3216 metric SMD).
- **Evidence:** `Manufacturer_Part_Number` = `MCMHR50V105M4X7`.
  - Your inventory record #746 calls it "1uF Electro, Radial, THT".
  - Distributors list it as a radial-leaded electrolytic, 4 mm diameter (see Sources).
  - C4, C8 and C9 also have `MPN` = `CL31B105KBHNFNE` (3216 metric, 50 V, X7R), which is correct for the footprint. **C41 and C42 have no alternative MPN.**
- **C41/C42 position:** on `/PVDD`, up to 19 V plus 32.4 V surge. They are the 1 µF mid-frequency PVCC bypass that TI recommends.
- **No copper change is needed.** Fix the fields only:
  - Set `Manufacturer_Part_Number` to `CL31B105KBHNFNE` (Samsung, 50 V X7R, 3216 metric) on all five, or another 50 V X7R 3216 metric 1 µF part.
  - Expect about 0.4–0.5 µF effective at 19 V on C41/C42. That is still inside TI's 100 nF–1 µF range.
- **Classification:** this blocks the **parts order**, not the PCB order.

---

## 3. Should fix (low cost, worth doing in this order)

### S1. Buck U3 input bypass is about 5.5 mm from VIN/GND, reached through a 0.3 mm track [verified]

- **Geometry:**
  - U3 (LMR51430, TSOT-23-6): VIN pin 3 at (171.64, 81.50), GND pin 1 at (173.54, 81.50).
  - C46 (100 nF) pads: + (172.68, 86.83), − (175.81, 86.83). Pad centres are **5.4 mm from VIN and 5.8 mm from GND**.
  - C45 (10 µF) is a further 2.4 mm away.
  - The VIN feed is a 0.3 mm track: pin 3 → (171.64, 82.40) → (172.59, 83.35) → EN pin 5 → (172.59, 86.74) → C46.
  - The return is through the F.Cu GND pour. U3's GND pin is 5.1 mm from the nearest GND via.
- **Datasheet:** LMR51430 (SLUSEF4A), §9.4.1, p.21:
  > "The input bypass capacitor CIN must be placed as close as possible to the VIN and GND pins."
- **Note:** C45/C46 moved about 2 mm closer since the 27 Oct PCB, but the hot loop is still long and narrow. This does not prevent operation. It is the main EMI/ringing source on the board, and it was the circuit with the start-up problem on board 1.
- **Fix:** put C46 (and ideally C45) directly beside pins 3/1, with a short, wide VIN connection. A small local GND pour from C46 − to pin 1 with two vias to In1 would also help. The SW node (pin 2 → L1, 3.0 mm, 0.3 mm wide) and FB divider (R23/R24 within about 3 mm) are fine.

### S2. C28 (GVDD) now sits under the HS1 heatsink body [suspected mechanical conflict; needs a physical check]

- **Geometry:**
  - C28 fab outline x 136.28–137.53, y 119.90–121.90.
  - HS1 (ATS-TI1OP-521-C1-R1, rotated 90°, centre (142.80, 121.54)): body x 135.85–149.75, y 96.54–146.54.
  - The heatsink's 1 mm contact land is 9.525 mm wide (x 138.04–147.57) per the project footprint's Cmts.User layer. That width is called illustrative in `review/ATS-TI1OP-521-C1-R1/README.md`.
  - So C28 is **0.5 mm outside the land edge**, under the tapered shoulder.
- **Height:** a 2012 metric 1 µF / 25 V MLCC is typically about 1.25 mm tall (KEMET C0805C105K3RACTU; check KEMET's thickness table). U1 is 1.00–1.15 mm (TI DAD0032A).
- **History:** C28 moved from (126.37, 121.54) to (136.91, 120.90) after the owner's 23 Oct HS1 fit check (lesson 2). That check therefore did not cover C28's new position. The bootstrap caps C24–C27 also overhang the body edge, but they are 1.4 mm outside the land and their positions were covered by that check.
- **Fix:** measure the real heatsink's underside profile 5–6.5 mm from its centreline. If there is less than about 0.3 mm clearance over C28, choose one:
  - Use a lower-profile 1 µF 2012 metric part (0.85 mm thick versions exist).
  - Put C28 on B.Cu under pins 6–9 with two vias.

  Either way, C28 stays within about 3 mm of pin 7.

### S3. ERC error: GND has no power flag (`power_pin_not_driven`, #PWR01 on Power) [verified]

- **Cause:** commit `a67670d` removed the PWR_FLAGs at (48.26, 66.04), (106.68, 50.8) and (223.52, 114.3). One of them evidently flagged GND at the old input.
- **Fix:** add a PWR_FLAG on GND at J3 pin 2. This is ERC hygiene only; no hardware effect.

### S4. DRC errors (2) [verified]

1. **`courtyards_overlap` IC2 / IC3** (reset and boot tactile switches).
   - Courtyards y 71.18–79.18 and 78.68–86.68 overlap by 0.5 mm.
   - The 6 × 6 mm bodies are about 1.5 mm apart, and the placement has not changed since the 27 Oct PCB.
   - Physically fine. Move one switch 0.5 mm, or document a DRC exclusion with that reason.
2. **`starved_thermal` U2 pad 20 (SCK → GND):** 1 spoke, minimum 2.
   - Electrically fine (SCK is a grounded input).
   - Add a short GND stub or via, or lower the minimum for that pad.

### S5. HS1 on the board is a stripped copy of its library footprint [verified]

- **Evidence:** DRC reports `lib_footprint_mismatch` for HS1. The board instance has only a Dwgs.User cross-hair and two NPTH holes. The project library version adds:
  - F.CrtYd end-foot reservations
  - a 50 × 13.9 mm F.Fab body
  - Cmts.User contact-land guides
- **Effect:** DRC currently cannot protect the heatsink feet.
- **Manual check today:** feet regions x 135.15–150.45, y 96.04–107.04 and 136.04–147.04 contain **no components, tracks or vias**. Only the F.Cu GND pour lies under them.
- **Fix:** update HS1 from the library (Tools → Update Footprints from Library, HS1 only) so the foot courtyards are enforced.

### S6. Power-entry layout does not follow the Power sheet's own LAYOUT note [verified]

The note says "D4 close to Q2, short GND return. C43/D5/R37 close to Q2 pin 4."

- **D4:** cathode (182.63, 79.89) is **9.7 mm** from Q2 S1 (192.36, 79.45), joined by a 0.3 mm track through D3. D4's GND return is good (pour, via 2.0 mm away).
- **C43/D5/R37 cluster:** about 9–14 mm from Q2 pin 4, joined by 0.3 mm GATE tracks.
- **Assessment:** the soft-start network is low-current and high-impedance, so distance is not critical. The TVS lead inductance does reduce clamping on fast edges.
- **Fix:** widen the VS track from Q2 pin 1 to D4 (≥1 mm, or make it part of the VS pour), or move D4 next to C29. Update the note if the cluster stays where it is.

### S7. BOM completeness [verified]

- **Fitted parts with no MPN** (beyond the six deliberate blanks):
  - J1: JST B10B-XH-A, per its footprint name.
  - J4: 1×3 2.54 mm header.
  - JP1: wire link on the TestPoint_2Pads footprint (could be marked "wire link, not purchased").
  - R12–R15: `Manufacturer_Name` blank. Their MPNs are Stackpole RMCF0805….
- **Cosmetic:** R21, R26 and R39 have the Mouser order code `660-RK73B2ATTD103J` in `Manufacturer_Part_Number`. The correct MPN `RK73B2ATTD103J` is in `MPN`.

---

## 4. Notes / cosmetic

- **Silkscreen typo [verified]:** board title text reads "ESP32 / PCM5122 / **TDA3126**". It should be TPA3126.
- **Stale reference [verified]:** D4 `Assembly_Note` says "Behind **Q1A**". It should say "Q2 unit A".
- **PCB fields not yet updated [verified, expected per brief §8]:** DRC parity reports 6 `footprint_symbol_field_mismatch` warnings (C29, C46, C48, R23, R24, R27: PCB still shows the old Manufacturer_Name). Nets and footprints are unaffected. Run Update PCB from Schematic before generating the assembly BOM/CPL.
- **Drill export [verified]:**
  - The default `kicad-cli pcb export drill` wrote one `MixedPlating` file, with the NPTH 3.2 mm holes merged with the PTH.
  - For JLCPCB, export separate PTH and NPTH files (`--excellon-separate-th`), or tick "PTH and NPTH in single file" off in the GUI dialog.
  - All copper layers, mask, silk, paste and Edge.Cuts plotted without errors.
- **Film input caps C1/C2/C5/C6 (lesson 4) [verified]:**
  - Bodies end at x = 134.05. That is **4.4 mm** from U1's lead tips (x 138.47) and **1.8 mm** from the HS1 body outline (x 135.85).
  - They moved only 0.9 mm further away than on the 27 Oct PCB.
  - The fix for the melting is procedural: shield them with Kapton or foil, or fit them after U1/HS1, during any U1 hot-air rework.
- **Bulk PVDD electrolytics:** C35/C36 are 12.6–13.0 mm from pins 17/32. Acceptable with C33/C34 (100 nF), C56/C57 (1 nF) and C41/C42 (1 µF) local.
- **Stack-up [verified]:**
  - F.Cu / 0.1 mm / In1 GND / 1.24 mm core / In2 / 0.1 mm / B.Cu, so In2 and B.Cu reference each other more closely than they reference GND.
  - Today the I2C (B.Cu) and I2S (In2) routes do not overlap or run parallel, so this is fine.
  - Keep it in mind for future B.Cu routing over In2 clocks. JLCPCB will substitute its own stack (for example JLC04161H-7628) unless you specify one.
- **Heatsink is floating (no net) [verified]:** allowed by TI SLOS942 pin table p.6: "If not connected to GND, leave floating". GND is preferred for best performance. Black anodising is not a guaranteed insulator; the feet sit only over the GND pour, so that is safe.
- **ERC warnings (27) [verified, harmless]:**
  - 25 × `endpoint_off_grid` on C33–C36, C56, C57 and their GND symbols. The netlist confirms each is connected to PVDD/GND as intended.
  - 2 × `lib_symbol_issues`: Q2's embedded symbol comes from library `PowerIn`, which is not in this project's sym-lib-table. The embedded copy is used; "Update symbol from library" will fail for Q2 until the library is added.
- **DRC warnings (9) [verified, harmless]:**
  - 3 logo footprints (G***) are not found in `Custom`. They are board-only and embedded.
  - `lib_footprint_mismatch` on H1–H4 and U1. U1's 32 pads are identical to the KiCad 10 library copy; only a Cmts.User graphic differs.
  - HS1: see S5.
- **1N4740A [verified]:** at the circuit's <0.2 mA zener current (IZT is 25 mA), the clamp will sit somewhat below 10 V. That is still more than enough VGS: DMP4025LSD RDS(on) is 25 mΩ max at −10 V and 45 mΩ at −4.5 V.
- **SMBJ20A datasheet not retrieved:** littelfuse.com returned HTTP 403 to automated fetches. The values in D4's Assembly_Note are the standard JEDEC SMBJ20A figures (VR 20 V, VBR ≥22.2 V, VC 32.4 V). Check them against the Littelfuse PDF manually.
- **Thermal [not tested]:** HS1 is rated 8.5 °C/W at 200 LFM, with no still-air figure. At about 4 W of U1 dissipation (2 × 15 W at about 88 %), expect a substantial rise in a closed enclosure. Bench thermal validation is still needed, as the Amp note already says.
- **Logo footprints** have no courtyard. Silk-only, harmless.

---

## 5. Checked and OK

### §5 firmware contract

Every row was checked in the schematic netlist **and** the PCB pad nets. All match.

| Function | GPIO / pin | Result |
|---|---|---|
| I2S BCK | 26 / 11 → R5 22R → U2.21 | ✓ |
| I2S LRCK | 25 / 10 → R4 22R → U2.23 | ✓ |
| I2S DATA | 13 / 16 → R9 22R → U2.22 DIN | ✓ |
| SDA | 21 / 33, R33 4k7 → 3V3-ESP, U2.11 | ✓ |
| SCL | 19 / 31, R31 4k7 → 3V3-ESP, U2.12 | ✓ |
| DAC XSMT | 18 / 30, R32 10k → GND, U2.25 | ✓ |
| Amp SDZ | 27 / 12 → R21 10k → AMP_SDZ, C30 100n, R25 100k → GND, U1.2 | ✓ |
| Amp MUTE | 23 / 37 → R26 10k → AMP_MUTE, C31 100n, R29 100k → 3V3, U1.12 | ✓ |
| Amp FAULTZ | 35 / 7, R30 100k → 3V3, U1.3 | ✓ |
| PVDD sense | 36 / 4: R27 100k / R28 10k, C53 100n. 19 V → 1.73 V; 32.4 V surge → 2.95 V | ✓ |
| Volume | 34 / 6: R39 10k from J1.3, R41 22k → GND, C58 100n | ✓ |
| Mode button | 22 / 36, R35 10k pull-up, J1.2 | ✓ |
| Wi-Fi LED | 32 / 8 → R8 1k → J1.8 | ✓ |
| BT LED | 33 / 9 → R7 1k → J1.6 | ✓ |
| Boot / reset | IO0 / 25: R11 10k, IC3. EN / 3: R10 10k, C4 1 µF, IC2 | ✓ |
| UART | TX0 / 35 → J4.3; RX0 / 34 → J4.2; J4.1 GND; **no 3V3** | ✓ |
| Strapping / reserved | IO12 (14), IO2 (24), IO15 (23), IO5 (29) unconnected. Pads 17–22, 27, 28, 32 unconnected | ✓ |

### §6 lessons from board 1

| # | Check | Measured |
|---|---|---|
| 1 | GVDD net = U1.6 + U1.7 + C28 only | ✓ netlist and PCB |
| 2 | C28 to U1 | GVDD pad 2.35 mm (pin 6) / 2.43 mm (pin 7). GND pad 2.36 mm from pin 9; GND via 1.40 mm from the pad. ✓ (was 17 mm). See S2 for heatsink height. |
| 3 | PVCC decoupling | C34 (100 nF) 2.04 mm from pin 32; C33 (100 nF) 2.08 mm from pin 17. C56/C57 (1 nF) 2.6–2.8 mm. C41/C42 (1 µF) about 7.5 mm. C35/C36 bulk 12.6–13.0 mm. ✓ |
| 4 | Film caps to U1 / HS1 | 4.4 mm to U1 leads, 1.8 mm to HS1 body. Placement essentially unchanged; see Notes. |
| 5 | I2C vs I2S | SDA/SCL on B.Cu (plus F.Cu stubs). BCK/LRCK/DATA on In2. In1 GND continuous under every sample of every route except via antipads (single fill polygon). **No parallel run** (within 15°) closer than 5 mm. Closest approach 0.89 mm centre-to-centre (about 0.6 mm edge) over under 1 mm, on different layers, at the U2 pins. Long runs are ≥6.6 mm apart. No crossings. The 35 mm SCL∥LRCK of board 1 is gone. ✓ |
| 6 | J4 has no 3V3 | J4: 1 GND, 2 RX, 3 TX ✓ |
| 7 | GND-tied amp pins | MODSEL (1), GND (9), AM2–0 (13–15), GND (22, 25, 28) all connect to the F.Cu GND pour, each with a GND via 1.4–1.9 mm away to solid In1. No traces or jumpers. ✓ |

### §7 power entry

- Every net matches the brief exactly (J3.1→F1.1; VIN_F; VS; GATE; NSS; PVDD; PWR_SW).
- Diode orientations: D3 K→VS, D4 K→VS, D5 K→GATE.
- Values: R36 100k, R19 47k, R37 1M, C43 220 nF 50 V X7R (CL21B224KBFNNNE), D3 1N4740A, D4 SMBJ20A, D5 1N4148W.
- **Q2 pinout** matches DMP4025LSD (DS35937 Rev 4-3): 1 S1, 2 G1, 3 S2, 4 G2, 5–6 D2, 7–8 D1. D1 faces the input. VDS −40 V; VGS ±20 V, clamped to 10 V.
- **Source-to-source copper:** pins 1 and 3 are joined by the VS pour under the package, a band about 2.3 mm wide. Adequate for 3 A.
- **Drain copper:** VIN_F pour (about 33 mm²) and PVDD pour (about 47 mm²). J3→F1 is 1.0 mm on F.Cu.
- **Q2 thermal:** about 0.1 W per FET at 2 A. RθJA 70 °C/W (both dies) gives about +14 °C. ✓
- **Voltage ratings:**
  - C35/C36/C47 are 35 V ZLH, above the 32.4 V clamp ✓.
  - Ceramics on PVDD/VS: C33/C34 50 V, C56/C57 50 V, C45 50 V, C43 50 V. C29 and C46 must be 50 V (blank MPNs). C41/C42: see B2.
  - TPA3126 abs max 30 V and LMR51430 abs max 36 V; TVS limited ✓.
- **Soft-start note arithmetic** reproduced: 19 V → 1.48 V/ms, about 13 ms, about 1.0 A into 660 µF. 12 V → 0.80 V/ms ✓.

### Other schematic checks

- **TPA3126:** pins match the TI typical application.
  - MODSEL, AM0–2 and GND pins on GND. GAIN/SLV is 5k6 to GND with R2 open, giving master 20 dB per SLOS942 Table 1.
  - PLIMIT tied to GVDD; C28 1 µF covers the "1 µF PLIMIT to ground" note.
  - AVCC (17) on PVDD.
  - Bootstrap pairing (220 nF, 25 V): BSPL→OUTPL, BSNL→OUTNL, BSPR→OUTPR, BSNR→OUTNR.
  - SYNC no-connect.
- **Output filter:** 10 µH per leg plus 680 nF (450 V PP film) per leg to GND. RC branches 10 nF C0G + 3R3.
- **Input:** 1k2/1k5 pad, 1 µF film coupling, 820R references on the unused inputs.
- **L2/L3:** CSAD0660 windings 1–2 and 4–3 per the Codaca drawing. L2: 1 SW_WN → 2 J16.2, 4 SW_WP → 3 J16.1. L3: 1 SW_TN → 2 J17.2, 4 SW_TP → 3 TW_FILTER_P → C21/JP1 → J17.1. Each OUT and its speaker terminal share a winding. Footprint pad geometry matches the drawing. ✓
- **PCM5122:** MODE1 = GND, MODE2 = AVDD gives I2C mode; ADR1 = ADR2 = 0 gives 0x4C. SCK on GND (3-wire, BCK PLL). VCOM on GND (VREF mode). Unused GPIO3–6 have internal pull-downs, so leaving them unconnected is fine.
- **IC4 TPS7A2033:** EN tied to IN, N/C open.
- **5V_PRE loads at worst-case 5.14 V** (0.609 V × (1 + 101k/13.56k)):
  - TLV1117LV recommended max 5.5 V ✓
  - TPS7A20 max 6.0 V ✓
  - C49/C50/C55 25 V, C51/C52 16 V, C7/C10 50 V ✓
- **U3:** LMR51430XF = 500 kHz FPWM, matching the note.
- **Hierarchy:** no single-node nets. AMP_ENABLE→R21→AMP_SDZ and AMP_MUTE_CMD→R26→AMP_MUTE each go through their intended series resistor.
- **MPN package and voltage decoding:** every other capacitor and resistor MPN matches its footprint and rating.
- **Documentation:**
  - All five title blocks say "Pre-order C", 2026-11-18.
  - The root, Power (Q2/D3/D4/D5/C43/R19/R36/R37; 13k7 = 4.98 V; TLV1117 dissipation), Amp (PLIMIT to GVDD; 15 W DSP-limited), DAC and ESP32 (J1 10-pin, J4 GND/RX/TX) notes match the design. Exceptions: the Power LAYOUT note (S6) and D4's Assembly_Note (Notes).

### PCB checks

- **DRC:** 0 unconnected items. Parity: footprints and nets match. The only parity items are the 6 expected field warnings.
- **No leftover footprints.** Since the 27 Oct PCB, Q1 (DPAK), D1, D2, F2, R22 and J2 are gone. R19/C29 are reused in the power entry. U1 pin 6 is on GVDD. JP1 is current (tweeter link).
- **Speaker outputs:** SW nodes and filtered outputs are pours on F.Cu. J16/J17 are KK-396 (7 A).
- **Silkscreen:**
  - J3 "+ −" matches pin 1 = + (right) ✓
  - J16/J17 "− +" (90°) matches pin 1 = + at the top ✓
  - J4 "TX RX G" matches the pads ✓
  - J1 "1" and "10" and the 10-line legend match the netlist ✓
  - Electrolytic "+", diode cathode bars and the D3 "K" are present.
- **Manufacturing:** 4 layers, In1 = GND pour. Min track 0.2 mm (2 segments; the rest 0.3/1.0 mm). Min clearance 0.2 mm. Vias 0.6/0.3 mm. Smallest PTH drill 0.30 mm (vias), smallest component drill 0.75 mm. **No feature below 0.127 mm or a 0.3 mm drill.** Board 100.0 × 86.5 mm.
- **Fills:** DRC with `--refill-zones` (run on a copy) gives the same result, so the saved fills are current.

---

## 6. Tool summary

| Item | Result |
|---|---|
| kicad-cli | 10.0.5 |
| Commit reviewed | `1264dd3` (PCB from `a67670d`) |
| ERC | 28 violations: **1 error** (GND power flag, S3), 27 warnings (25 off-grid, 2 lib-symbol) |
| DRC | 11 violations: **2 errors** (courtyard IC2/IC3, starved thermal U2.20; S4), 9 warnings |
| Unconnected items | 0 |
| Schematic parity | 6 warnings (field mismatch on the six blank-MPN parts) |
| Gerber / drill | All layers plotted, no errors (scratch folder outside the repo). Drill file is MixedPlating (see Notes). |
| Outputs | `erc.json`, `drc.json`, `netlist.xml`, `bom.csv` (grouped, with MPN columns) |

### MPN to choose (the six deliberate blanks)

| Ref | Value | Package (footprint) | Rating | Note |
|---|---|---|---|---|
| C29 | 100 nF | 3216 metric | 50 V X7R | On VS. `C1206C104K5RACTU` is already in this BOM (C3 etc.) |
| C46 | 100 nF | 3216 metric | 50 V X7R | Buck input HF bypass; same option as C29 |
| C48 | 100 nF | 3216 metric | ≥16 V X7R (50 V fine) | Buck bootstrap; same option |
| R23 | 100k 1 % | 2012 metric | — | `RC0805FR-07100KL` is already in this BOM (R36) |
| R24 | 13k7 1 % | 2012 metric | — | For example Yageo RC0805FR-0713K7L |
| R27 | 100k 1 % | 2012 metric | ≥ 32 V working | Same as R23 |

### Status

Schematic verified against the brief and datasheets. Layout reviewed against the brief's checks. Not simulated, not bench-tested, not thermally tested. Not production-ready until B1–B2 are resolved.

### Sources

- Diodes Inc. DMP4025LSD, DS35937 Rev 4-3 (Jan 2023): https://www.diodes.com/datasheet/download/DMP4025LSD.pdf
- Vishay 1N4728A–1N4764A (1N4740A parameters): https://www.vishay.com/docs/85816/1n4728a.pdf
- MCMHR50V105M4X7 identity: https://octopart.com/part/multicomp/MCMHR50V105M4X7, https://www.element14.cn/en-CN/multicomp-pro/mcmhr50v105m4x7/cap-1-f-50v-20/dp/1871015, and inventory record #746
- Existing project copies: TI SLOS942 (TPA3126D2), SLUSEF4A (LMR51430), PCM5122, TLV1117LV, TPS7A20, Codaca CSAD0660, ATS-TI1OP-521 drawing
