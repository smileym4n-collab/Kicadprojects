# TPA3250PFFB — BOM sourcing status (2026-12-04)

Generated from `tools/set_mfr_fields.py`, which wrote the same Manufacturer_Name / Manufacturer_Part_Number into the schematic. Stock and on-order status are from the parts inventory on 2026-12-04. Single supplier for the build: Mouser UK. Quantities are per board set (one of each PCB). H1–H12 (mounting holes) and TP1 (pad) carry no part.

## To buy

| Refs | Qty | Manufacturer | MPN | Notes |
|---|---|---|---|---|
| C10, C12 | 2 | Murata | GRM2165C1H470JA01D | 47 pF 50 V C0G 2012 (inventory 47 pF is 1608 size) |
| C65 | 1 | KEMET | C315C334K5R5TA | 330 nF 50 V X7R radial 2.54 mm (Goldmax C315, 3.8 mm body) |
| C68 | 1 | KEMET | C315C104K5R5TA | 100 nF 50 V X7R radial 2.54 mm |
| D1 | 1 | onsemi | SZMMSZ4699T1G | Q1 gate zener, user choice (Mouser 863-SZMMSZ4699T1G) |
| F1 | 1 | Littelfuse | 39515000000 | TE5 395 series 5 A 125 V FAST-acting; 392 series is the time-lag version |
| IC1 | 1 | Analog Devices | LTC3260EDE#TRPBF |  |
| J1, J12, J21, J14, J15, J17, J23 | 7 | JST | B3B-XH-A(LF)(SN) | XH 3-way vertical |
| J2, J18, J22 | 3 | JST | B4B-XH-A(LF)(SN) | XH 4-way vertical |
| J5, J9 | 2 | JST | B8B-XH-A(LF)(SN) | XH 8-way vertical |
| J8, J19 | 2 | JST | B10B-XH-A(LF)(SN) | XH 10-way vertical |
| R1-R4 | 4 | Susumu | RG2012P-153-B-T5 | 15k 0.1% thin film (inventory 15k is 0.5%) |
| R5-R8 | 4 | Susumu | RG2012P-683-B-T5 | 68k 0.1% thin film |
| R120, R122 | 2 | Yageo | RC0805FR-07121KL | 121k 1% (LTC3260 ADJ) |
| R121, R123 | 2 | Yageo | RC0805FR-0724K9L | 24k9 1% (LTC3260 ADJ) |

33 parts on 14 lines.

## On order (check arrival before assembly)

| Refs | Qty | Manufacturer | MPN | Notes |
|---|---|---|---|---|
| C1, C2, C201, C202, C188-C191 | 8 | KEMET | MMK5225K63J06L4BULK | 2.2 uF 63 V PET, 10 on order |
| C37-C40 | 4 | Panasonic | ECW-FE2W105J | 1 uF 450 V PP output filter, 10 on order |
| L1-L4 | 4 | Wurth Elektronik | 7443631000 | WE-HCF 10 uH, 4 on order |
| U14 | 1 | Texas Instruments | ISOUSB211DPRQ1 | DPRQ1 on order; checked drop-in for DPR |
| U16 | 1 | Diodes Incorporated | AP7361C-33SP-13 |  |
| U17 | 1 | Espressif | ESP32-S3-PICO-1-N8R2 |  |
| U21 | 1 | Texas Instruments | TAD5242IRGER |  |
| Y1 | 1 | Abracon | ASELJ-E-22.5792MHZ-L-R-T |  |
| Y2 | 1 | Abracon | ASELJ-E-24.576MHZ-L-R-T |  |

22 parts on 9 lines.

## In stock

| Refs | Qty | Manufacturer | MPN | Notes |
|---|---|---|---|---|
| C3-C5, C9, C15, C36, C54, C56, C79, C101, C148, C150, C154-C156, C159, C160, C164, C194, C196, C199, C103, C105, C106, C126, C140, C143, C172-C174, C176-C178, C183 | 34 | Multicomp Pro | MC0603B104K500CT | 100 nF 50 V X7R 1608 |
| C6, C7, C17, C18, C119, C132, C161, C170, C175, C198 | 10 | KEMET | C0805C105K3RACTU | 1 uF 25 V X7R 2012; rails <= 12 V |
| C8, C86, C92, C165, C168, C171, C180, C203, C205-C207 | 11 | Taiyo Yuden | TMK316B7106KL-TD | 10 uF 25 V X7R 3216; rails <= 12 V |
| C11, C13 | 2 | Murata | GCM1885C2A470FA16D | 47 pF 100 V C0G 1%; inventory lists 2012 but GCM188 is 1608, matches footprint |
| C14, C16, C49, C52, C70, C73, C76, C83, C89 | 9 | Multicomp Pro | MCMR35V106M4X7 | 10 uF 35 V 4x7 mm; rails <= 12 V |
| C19, C82, C91, C208, C209 | 5 | Walsin | 0805N103J500CT | 10 nF 50 V C0G 2012 |
| C20-C23, C111, C112 | 6 | KEMET | R82DC4100AA60J | 1 uF 63 V PET 7.2x5.5 |
| C24-C27 | 4 | Walsin | 0805N221J500CT | 220 pF 50 V C0G |
| C28, C29, C34, C35, C41-C44 | 8 | Multicomp Pro | MC0805N102J500CT | 1 nF 50 V C0G (C28/C29/C34/C35 = PFFB C_fb_out, keep 1 nF) |
| C30-C33 | 4 | Murata | GRM2165C1H333JA01D | 33 nF 50 V C0G bootstrap |
| C45, C46 | 2 | Panasonic | EEU-FR1V102 | 1000 uF 35 V FR on PVDD 24 V (3 in stock) |
| C47, C48, C50, C51 | 4 | Murata | GRM31C5C1H224JE02L | 220 nF 50 V C0G Zobel |
| C53, C55, C57-C62, C72, C75, C78, C84, C87, C88, C90, C95, C99, C204 | 18 | Samsung | CL31B105KBHNFNE | 1 uF 50 V X7R 3216; most on PVDD 24 V |
| C63, C64, C93 | 3 | KEMET | C1206C104K5RACTU | 100 nF 50 V X7R 3216 |
| C69, C71, C74 | 3 | Samsung | CL31A226KAHNNNE | 22 uF 25 V X5R on +12V_BUCK (4 in stock) |
| C66, C67, C169 | 3 | Murata | GRM31CZ71C226ME15L | 22 uF 16 V X7R on 5 V / 3V3 (2 in stock + 20 on order) |
| C77, C80 | 2 | Panasonic | EEU-FR1V222L | 2200 uF 35 V FR on PVDD 24 V |
| C81, C102, C98 | 3 | Panasonic | EEU-FR1E470B | 47 uF 25 V FR 5 mm (2.0 mm leads into 2.5 mm footprint) |
| C104 | 1 | Panasonic | EEU-FR1E101 | 100 uF 25 V FR (exceeds the 16 V marked; C104 can see ~14 V) |
| C109, C110, C115, C116 | 4 | Panasonic | EEU-FR1C101B | 100 uF 16 V FR |
| C107, C108, C195, C197, C200 | 5 | Samsung | CL21A106KOQNNNF | 10 uF 16 V X5R 2012 |
| C149, C152, C162, C166 | 4 | Samsung | CL21B225KPFNNNE | 2.2 uF 10 V X7R, 3V3 rails |
| C151, C157, C158, C163 | 4 | Walsin | 0805B103K500CT | 10 nF 50 V X7R |
| C153, C167, C179 | 3 | Samsung | CL21A475KAQNNNE | 4.7 uF 25 V X5R |
| C192, C193 | 2 | Murata | GCM21B5C2E332FX01L | 3.3 nF 250 V C0G 1% |
| D2 | 1 | Diotec Semiconductor | 1N4007 |  |
| IC2 | 1 | Texas Instruments | TPS7A4901DRBR |  |
| IC3 | 1 | Nisshinbo | NJW1195AV-TE1 | 3 in stock (inventory NJW1195A) |
| J3, J4, J6, J7, J11 | 5 | Molex | 09-65-2028 | KK 396 2-way vertical friction lock (14 in stock) |
| J10, J16 | 2 | Multicomp Pro | MC34631 | 2.54 mm 3-way header |
| J20 | 1 | Multicomp Pro | MC34629 | 2.54 mm 2-way header |
| J13 | 1 | Same Sky | UJ2-B-HR-G-TH | USB-B right-angle; 1 in stock + 2 on order |
| K1 | 1 | TE Connectivity | SDT-S-112LMR2 | 1 in stock; LMR2 variant of the SDT-S-112LMR footprint part |
| L5 | 1 | Bourns | SRP6030WA-6R8M |  |
| L6 | 1 | Bourns | SRR1050A-120Y | only 1 in stock |
| Q1 | 1 | Diodes Incorporated | DMP4015SK3-13 |  |
| R9-R12 | 4 | Susumu | RR1220P-272-D | 2k7 0.5% thin film |
| R13, R30 | 2 | Stackpole | RMCF0805FT47K0 |  |
| R14 | 1 | Yageo | RC0805FR-0722KL |  |
| R15 | 1 | Stackpole | RMCF0805FT30K0 |  |
| R16-R19 | 4 | Susumu | RR1220P-183-D | 18k 0.5% thin film (PFFB) |
| R20-R23 | 4 | Susumu | RR1220P-202-D | 2k 0.5% thin film |
| R24, R25, R59, R77 | 4 | Susumu | RR1220P-103-D | 10k 0.5% thin film (R77 = PVDD sense) |
| R26-R29 | 4 | Stackpole | RPC2512JT1R00 | 1R 1.5 W 6332 Zobel |
| R31, R33, R41, R49, R50, R76 | 6 | Yageo | RT0805DRE07100KL | 100k 0.5% thin film (feedback/sense dividers) |
| R32 | 1 | KOA Speer | RK73H2ATTD1372F |  |
| R34 | 1 | Stackpole | RMCF0805FT5K23 |  |
| R35, R80 | 2 | KOA Speer | RK73Z2ATTD | 0R |
| R36, R44, R45 | 3 | Bourns | CR0805-JW-4R7ELF |  |
| R37-R40, R43 | 5 | Multicomp Pro | MCWR08W2R20FTL |  |
| R42 | 1 | KOA Speer | RK73H2ATTD1783F |  |
| R46, R53, R112, R113 | 4 | Susumu | RR1220P-101-D | 100R 0.5% thin film |
| R57 | 1 | Stackpole | RMCF0805FT1K00 |  |
| R58 | 1 | Stackpole | RMCF0805FT2K20 |  |
| R81 | 1 | KOA Speer | RK73B2ATTE104J |  |
| R82, R83, R98, R99, R111 | 5 | Yageo | RC0603FR-0710KL |  |
| R84, R85, R89-R91, R100, R101, R104 | 8 | KOA Speer | RK73B1JTTD220J |  |
| R86 | 1 | TT Electronics | ASC0805-470RFT5 |  |
| R88 | 1 | Stackpole | RMCF0805FT4K70 |  |
| R92 | 1 | Yageo | RC0603JR-072K2L |  |
| R114-R117 | 4 | Yageo | RT0805FRE10220RL | 220R 1% thin film |
| R118, R119 | 2 | Bourns | CR0805-JW-100ELF |  |
| U1, U2 | 2 | Texas Instruments | OPA1656IDR | 6 in stock |
| U3 | 1 | Texas Instruments | TPA3250DDVR | only 1 in stock, no spare |
| U4, U5 | 2 | Texas Instruments | LMR51430XFDDCR |  |
| U6 | 1 | Diodes Incorporated | AS7812AT-E1 | inventory "7812" (Diodes AS78xxA, TO-220); same IN/GND/OUT pinout as L7812 |
| U8, U15, U18 | 3 | Texas Instruments | TPS7A2033PDBVR |  |
| U12 | 1 | Microchip | ATTINY1614-SSN |  |
| U13 | 1 | STMicroelectronics | USBLC6-2SC6 |  |
| U19 | 1 | Nexperia | 74LVC1G157GW |  |

254 parts on 70 lines.

## Also to buy (not on the schematic BOM)

- JST XH cable housings XHP-3, XHP-4, XHP-8, XHP-10 and SXH-001T-P0.6 crimp contacts for the inter-board looms (J1/J12/J21/J14/J15/J17/J23, J2/J18/J22, J5/J9, J8/J19).
- Molex KK 396 2-way crimp housings and matching terminals for J3/J4/J6/J7/J11 (part number not yet chosen; select to match 09-65-2028).
- Spare TPA3250DDVR: only one in stock, none spare for a rework.

## Points to check

- **F1** 39515000000 is the 395 series **fast-acting** TE5. If a time-lag fuse was intended for PVDD inrush, the 392 series (e.g. 39215000000) fits the same footprint.
- **IC3** NJW1195AV-TE1: the 3 in stock cover it. The Mouser number on the symbol (513-NJW1194V-TE1, wrong part) is cleared. NJW1195AV-TE1 is not confirmed as a Mouser line.
- **J3/J4/J6/J7/J11** footprint is Molex A-41791-0002; stock part 09-65-2028 is the KK 396 friction-lock header on the same 3.96 mm 2-way pattern. Check peg/pin fit against one part before ordering boards.
- **J13** footprint name is `USBC`, value "USB-B CONNECTOR"; MPN UJ2-B-HR-G-TH from stock. Unchanged here.
- **K1** stock part is SDT-S-112LMR2; the PCB MPN field still says SDT-S-112LMR until Update PCB.
- **C98/C102/C81** EEU-FR1E470B (5 mm, 2.0 mm leads) into a 2.5 mm pitch footprint.
- **C104** marked 16 V, stock part is 25 V: fine. **C45/C46** 35 V on 24 V PVDD.
- **U6** stock is Diodes AS7812AT-E1 (inventory "7812"); same IN/GND/OUT as L7812.
- **LMK1C1102APWR** (10 on order) is not used on this schematic BOM.
- The two WIMA 2.2 µF caps in stock may be wanted for BTL_Interface; C1/C2/C188–C191/C201/C202 use the KEMET MMK on order instead.
