# Notch: trimmed twin-T for DAC THD measurement

Status: **schematic drawn, ERC clean (0 errors, 0 warnings), nets checked by netlist export. All footprints assigned (J1/J2 via the project library). PCB: parts placed and GND planes poured, no tracks routed yet.** Not laid out, not simulated in SPICE, not built. The numbers below come from a nodal model of the network (component values, tolerances and trim network), not from bench results.

## Why the stripboard unit stopped at 58 dB

The old circuit was a passive twin-T with no adjustment: 4k7 / 33 nF (PET, 5%). A twin-T has two null conditions, frequency and balance. The DAC frequency can satisfy the first, but nothing on the board could set the second. With the balance fixed by part tolerances, the best null at the best frequency is:

| Parts | Untrimmed best null (median, 10–90 %) |
|---|---|
| 1% R, 5% C (close to the old build) | 52 dB (45–67) |
| 0.5% R, 1% C | 65 dB (57–80) |
| 0.1% R, 0.1% C | 83 dB (76–98) |

A single 0.1% error in R/2 alone limits the null to about 78 dB. Buying tighter parts does not fix this; a balance trim does. PET dielectric in the notch arms is a second problem, because those caps carry the full signal.

## What changed

1. **Two orthogonal trims, both injecting into the C-arm midpoint (CT).** U1B makes DRV_INV = −DRV. Each 25-turn trimmer sits across DRV and DRV_INV, so its wiper sweeps −DRV…+DRV and mid-travel injects nothing.
   - DEPTH (RV1 coarse via 470k, RV2 fine via 2.2M) injects current in phase with DRV.
   - TUNE (RV3 coarse via 330p, RV4 fine via 47p) injects current 90° from DRV.

   The two move the residual at 88–90° to each other, so they do not interact. Wiper current is a few µA through ≥470 kΩ, so contact resistance and cermet tempco hardly matter. Temperature drift of f0 moves the residual along TUNE only.
2. **Linear notch parts.** 15k thin film and 10 nF C0G. The nominal f0 is 1061 Hz; the trim network shifts the null to about 1071 Hz, and over tolerances it falls between 1060 and 1082 Hz.
3. **Drive is always buffered** (OPA1656 follower). The DAC sees 100 kΩ, not the twin-T's 3–6 kΩ load. Source impedance does not affect the null, and neither does load on the NOTCH node, because NOTCH sits at 0 V at the null.
4. **Notch-output follower, then three ×1/×10 stages** for a residual gain of ×1, ×10, ×100 or ×1000. Each stage is DC-coupled in its gain leg, so the gain is flat (10.00, ±0.1 dB). A 1.6 Hz film coupling network sits between stages. The old 1 k + 1 µF gain leg gave ×10.87 at 1 kHz and needed calibrating at each harmonic.
5. **On-board CAL path (JP1).** A 0.1% divider, −39.21 dB including R13's loading, feeds the same gain chain, so you can measure the fundamental through the same path without clipping.
6. **Supply.** Still an external ±15 V bench supply. I added two 1N5819 reverse-polarity clamps and 100 nF per rail at every op-amp; these need a current-limited supply. Tell me if you'd rather not have the clamps.

## Modelled performance

| Item | Value |
|---|---|
| Trim resolution (1/2000 of travel) | DEPTH coarse −102 dB, fine −116 dB; TUNE coarse −102 dB, fine −119 dB |
| Coarse trim range used by worst-case tolerances | DEPTH 0.32–0.68 of travel, TUNE 0.16–0.84 (at a fixed 1070.6 Hz) |
| Null drift with temperature | ~ −92 to −98 dB per 1 °C of f0 drift (25–50 ppm/°C). Retouch TUNE FINE. |
| Stray IN→NOTCH capacitance | 0.1 pF gives −103 dB. It trims out if it stays constant, but it needs a ground guard and a lid. |
| Notch output noise | 11 nV/√Hz at f0. That is about −166 dB re 2 Vrms per bin in a 128k FFT, and −122 dB re 2 Vrms over 20 Hz–20 kHz. |
| Realistic result | 100 dB+ momentarily, about 90–100 dB held without retouching, limited by thermal drift |

Twin-T response at the harmonics, to subtract from each measured harmonic (theory, ±0.05 dB over tolerances):

| H2 | H3 | H4 | H5 | H6 | H7 | H8 | H9 | H10 | 20 kHz |
|---|---|---|---|---|---|---|---|---|---|
| −9.23 | −5.31 | −3.53 | −2.55 | −1.95 | −1.55 | −1.28 | −1.08 | −0.94 | −0.41 dB |

THD of harmonic n:

THD_n (dB) = L_notch(n·f) − L_cal(f) − 20·log(G_N / G_C) − 39.21 − H(n)

where G_N and G_C are the gain settings used in NOTCH and CAL.

## Tolerances needed

| Part | Need | Why |
|---|---|---|
| R5–R8 (15k) | 0.5% thin film, one batch | Keeps DEPTH inside its coarse range. 0.1% is not needed. |
| C1–C4 (10 nF) | **C0G**, 1% (2% at most), one batch | 5% would push DEPTH out of range. C0G for linearity. |
| R9/R10, C5/C6 | 1% / C0G 5% | Only set the trim span |
| R11/R12 (CAL) | 0.1% | The CAL ratio is used directly in the THD sum |
| R14/R17/R20, R15/R18/R21 | 0.5% | Stage gain 10.00 ±0.1 dB |
| RV1–RV4 | 100k, 25-turn cermet | Ratio stability matters, absolute value does not |

## BOM: what's in stock and what to buy

**From inventory (enough stock for one board):** OPA1656 ×3 (6 in stock), Susumu RR 15k ×4, Multicomp 10 nF 1% C0G ×4 (10), Susumu RG 47k 0.1% ×1, Panasonic ERA 523R 0.1% ×1, Susumu RR 47k ×2, 18k ×3, 2k ×3, 1k ×1, 100R ×1, Yageo RT 100k ×4, 470k ×1, RC 2.2M ×1, Cal-Chip 330p C0G ×1, Murata 47p 1% C0G ×4 (7), KEMET R82 1 µF ×3, Panasonic FR 47 µF/50 V ×2, 100 nF X7R 1608 ×6, 1N5819 ×2, generic 100k multi-turn ×4 (5), Multicomp MC34631 3-way header ×1.

**To buy:**
- J1 RCJ-013 (white, DAC IN) and J2 RCJ-012 (red, RESIDUAL OUT): Same Sky right-angle PCB RCA jacks, none in stock. Any RCJ-01x colour fits the same footprint. I haven't checked UK distributor stock.
- 2.54 mm pin header strip (one 1×3 and three 1×2) and four shunts. The headers in stock are friction-lock MC34 types, which don't take shunts.
- Recommended: 4× Bourns 3296W-1-104LF (genuine) in place of the generic 100k trimmers, for wiper stability at the null.

## Checks still open

- **Inventory record:** Murata GCM1885C2A470FA16D is a 1608 metric part, but the inventory lists it as 2012. I used a 1608 footprint.
- **Footprints to check against the actual parts:** KEMET R82 1 µF body (7.2 × 5.0 mm, 5 mm pitch); Panasonic FR 47 µF/50 V (6.3 mm, 2.5 mm pitch); the generic trimmers' pinout against the 3296W footprint; MC34631 against the Molex KK-254 footprint.
- **J1/J2 footprint:** `Notch:Jack_RCA_SameSky_RCJ-01x_Horizontal` (project library). It follows the RCJ-01 datasheet layout (rev 1.06, `rcj-01.pdf` in this folder) and Same Sky's own RCJ-011 CAD download:
  - Shell legs: Ø2.6 at ±5.00 mm, in a row at the back of the body.
  - Tip (pad 2): Ø1.7, centred in that row. The 1.3 mm centre-contact blade comes down the back of the jack.
  - Sleeve (pad 1): front-centre tab, Ø2.6, 4.50 mm forward of the row, near the body front face. The legs are also pad 1.
  - Barrel: points to +Y and overhangs the board edge.

  The 3D model (`Notch.3dshapes/RCJ-011.step`) is placed and checked in a KiCad render: every pin lands in its hole. My first version, drawn from the datasheet alone, had the two centre holes and the barrel direction the wrong way round; the vendor CAD caught it.

  Pad numbers follow the datasheet (1 = sleeve, 2 = tip). The project symbol `Notch:RCA_Jack` matches that numbering; KiCad's Conn_Coaxial has it the other way round.

  The STEP model is SnapMagic-licensed: use it in your own designs, but don't upload or redistribute it (for example to a public repository).
- **REW:** I haven't checked REW's generator frequency resolution. The TUNE trims make the board independent of it.

## Layout guidance (for when we get to the PCB)

- 4-layer recommended: L2 solid GND, L3 GND/±15 V. Two layers can work with a solid bottom plane, but four shield the high-impedance CT, RT and NOTCH nodes better.
- Keep the twin-T compact and away from the op-amps and electrolytics, so heat gradients don't move f0. Run a grounded guard between the DRV copper and the NOTCH/CT copper.
- Return the C1/C2 and R7/R8 grounds to the plane right at the part.
- Put the trimmers on one edge so they can be reached with the lid on. A lid or shield can helps hold the null.

## PCB layout status (2026-12-01)

The board is routed and DRC-clean. It has not been built.

- **Board:** 81 × 40 × 1.6 mm, 2 layers, 4 × M3 holes on a 74 × 33 mm pitch. The RCA barrels overhang each end by 6.4 mm.
- **Placement:** J1 → U1 → twin-T → U2 → U3 → J2, left to right. RV1–RV4 run along the top edge, power entry is at the bottom left, and the film coupling caps and jumpers sit along the bottom.
- **Copper:**
  - Top layer: all signals plus ±15 V at 0.5 mm. Signal tracks are 0.25 mm.
  - Bottom layer: a near-solid GND plane with a few short jumpers.
  - Both layers have GND pours. Each SMD GND pad has its own stub and via, plus 110 stitching vias.
  - Clearance is at least 0.2 mm; vias are 0.6 / 0.3 mm.
- **Parts change:** D1/D2 are now SS14 (SMA, in stock) instead of the 1N5819 (DO-41), to save space. The function is the same: 40 V, 1 A Schottky clamp.
- **DRC:** 0 errors, 0 unconnected items, 0 schematic-parity issues. The only warnings are 4 × `lib_footprint_mismatch` on H1–H4: KiCad's M3 footprint carries keepouts for 4 layers, and the 2-layer board drops them. They're harmless.
- **J3 GND pin:** connected solid to the top pour. The ±15 V tracks either side leave room for only one thermal spoke.
- **Silkscreen:** the small passives, trimmer and test-point references are on F.Fab only. The guide's assembly drawing shows all of them. The silkscreen carries the IC/connector/jumper references plus the user labels: DAC IN, TO ADC, ±15V/0V, DEPTH C/F, TUNE C/F, NOTCH/CAL, x10, DRV/NBUF/GND.

**Regenerating the board:** `ROUTER_PY=<python with numpy> tools/make_board.sh` rebuilds everything from the schematic: placement (`build_pcb.py`), routing (`router.py`, my own A* grid router), then pours, stitching and silk (`apply_routes.py`), then DRC. **It overwrites Notch.kicad_pcb**, so stop using it once you hand-edit the layout.

**User guide:** `Notch-User-Guide.pdf` covers set-up, nulling, the THD calculation, the correction table, troubleshooting, the BOM and the schematic. Its performance figures are modelled; it says so.

## Fabrication outputs (2026-12-01)

`fab/Notch-gerbers-JLCPCB.zip` is the upload. `fab/gerbers/` holds the same files, plus PDF drill maps for reference.

- **Gerbers:** F/B copper, mask, silk (with mask subtracted), paste and Edge.Cuts. Protel extensions, 4.6 mm format.
- **Drill:** Excellon in mm, absolute origin, PTH and NPTH in separate files.
  - PTH: 152 vias at 0.3 mm, plus pin holes from 0.75 to 2.6 mm.
  - NPTH: 4 × 3.2 mm mounting holes.
- **Checks:** DRC was clean right before export (0 errors, 0 unconnected, 0 parity issues). The outline in the Gerber measures 81.00 × 40.00 mm.
- **JLCPCB order settings:** 2 layers, 1.6 mm, 1 oz copper. Lead-free HASL or ENIG. Minimum track 0.25 mm and minimum hole 0.3 mm are both standard-process; no extra-cost options are needed. Add a stencil only if you want one; the paste layers are included.
