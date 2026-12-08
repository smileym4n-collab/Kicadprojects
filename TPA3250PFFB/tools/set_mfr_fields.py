"""Write Manufacturer_Name / Manufacturer_Part_Number on every TPA3250PFFB symbol, plus three tidy-ups.

Source of each choice is the user's parts inventory (2026-12-04); parts not in stock or on order are
marked BUY. Status per line goes to BOM_SOURCING.md, not into the schematic.

Also:
  - Q1 / IC3 footprint fields get their library prefix (Custom:, NJW1194:), matching the PCB.
  - IC3 value NJW1195 -> NJW1195A.
  - No-connect flags on TPA3250 OSC_IOP/OSC_IOM (U3 pins 13/14), ATtiny PB2 (U12 pin 7, dangling
    stub wire removed) and ESP32 GPIO39 (U17 pin 44).
  - An existing MPN field is set to the same value, and IC3's wrong Mouser number
    (513-NJW1194V-TE1) is cleared, so no symbol carries two different part numbers.

Usage: python3 tools/set_mfr_fields.py    (from the project folder, KiCad closed; safe to re-run)
"""
import re, uuid
from pathlib import Path

PRJ = Path(__file__).resolve().parent.parent
SHEETS = ['TPA3250PFFB', 'AMP', 'AUDIO_CLOCK', 'CONTROL', 'ESP32_UAC2', 'OUTPUT_INTERFACE', 'POWER',
          'USB_AUDIO_UAC2', 'USB_INTERFACE']


def refs(s):
    out = []
    for part in s.split(','):
        part = part.strip()
        m = re.match(r'([A-Z]+)(\d+)-[A-Z]*(\d+)$', part)
        if m:
            out += [f'{m[1]}{n}' for n in range(int(m[2]), int(m[3]) + 1)]
        elif part:
            out.append(part)
    return out


# (refs, manufacturer, MPN, status, note)
TABLE = [
    # ---- capacitors
    ('C1,C2,C201,C202,C188-C191', 'KEMET', 'MMK5225K63J06L4BULK', 'ON ORDER', '2.2 uF 63 V PET, 10 on order'),
    ('C3-C5,C9,C15,C36,C54,C56,C79,C101,C148,C150,C154-C156,C159,C160,C164,C194,C196,C199,C103,C105,C106,C126,C140,C143,C172-C174,C176-C178,C183', 'Multicomp Pro', 'MC0603B104K500CT', 'STOCK', '100 nF 50 V X7R 1608'),
    ('C6,C7,C17,C18,C119,C132,C161,C170,C175,C198', 'KEMET', 'C0805C105K3RACTU', 'STOCK', '1 uF 25 V X7R 2012; rails <= 12 V'),
    ('C8,C86,C92,C165,C168,C171,C180,C203,C205-C207', 'Taiyo Yuden', 'TMK316B7106KL-TD', 'STOCK', '10 uF 25 V X7R 3216; rails <= 12 V'),
    ('C10-C13', 'Murata', 'GCM1885C2A470FA16D', 'STOCK', '47 pF 100 V C0G 1% 1608 (C10/C12 moved to 1608 on 2026-12-06); inventory lists 2012 but GCM188 is 1608'),
    ('C14,C16,C49,C52,C70,C73,C76,C83,C89', 'Multicomp Pro', 'MCMR35V106M4X7', 'STOCK', '10 uF 35 V 4x7 mm; rails <= 12 V'),
    ('C19,C82,C91,C208,C209', 'Walsin', '0805N103J500CT', 'STOCK', '10 nF 50 V C0G 2012'),
    ('C20-C23,C111,C112', 'KEMET', 'R82DC4100AA60J', 'STOCK', '1 uF 63 V PET 7.2x5.5'),
    ('C24-C27', 'Walsin', '0805N221J500CT', 'STOCK', '220 pF 50 V C0G'),
    ('C28,C29,C34,C35,C41-C44', 'Multicomp Pro', 'MC0805N102J500CT', 'STOCK', '1 nF 50 V C0G (C28/C29/C34/C35 = PFFB C_fb_out, keep 1 nF)'),
    ('C30-C33', 'Murata', 'GRM2165C1H333JA01D', 'STOCK', '33 nF 50 V C0G bootstrap'),
    ('C37-C40', 'Panasonic', 'ECW-FE2W105J', 'ON ORDER', '1 uF 450 V PP output filter, 10 on order'),
    ('C45,C46', 'Panasonic', 'EEU-FR1V102', 'STOCK', '1000 uF 35 V FR on PVDD 24 V (3 in stock)'),
    ('C47,C48,C50,C51', 'Murata', 'GRM31C5C1H224JE02L', 'STOCK', '220 nF 50 V C0G Zobel'),
    ('C53,C55,C57-C62,C72,C75,C78,C84,C87,C88,C90,C95,C99,C204', 'Samsung', 'CL31B105KBHNFNE', 'STOCK', '1 uF 50 V X7R 3216; most on PVDD 24 V'),
    ('C63,C64,C93', 'KEMET', 'C1206C104K5RACTU', 'STOCK', '100 nF 50 V X7R 3216'),
    ('C65', 'KEMET', 'C315C334K5R5TA', 'BUY', '330 nF 50 V X7R radial 2.54 mm (Goldmax C315, 3.8 mm body)'),
    ('C68', 'KEMET', 'C315C104K5R5TA', 'BUY', '100 nF 50 V X7R radial 2.54 mm'),
    ('C69,C71,C74', 'Samsung', 'CL31A226KAHNNNE', 'STOCK', '22 uF 25 V X5R on +12V_BUCK (4 in stock)'),
    ('C66,C67,C169', 'Murata', 'GRM31CZ71C226ME15L', 'STOCK', '22 uF 16 V X7R on 5 V / 3V3 (2 in stock + 20 on order)'),
    ('C77,C80', 'Panasonic', 'EEU-FR1V222L', 'STOCK', '2200 uF 35 V FR on PVDD 24 V'),
    ('C81,C102,C98', 'Panasonic', 'EEU-FR1E470B', 'STOCK', '47 uF 25 V FR 5 mm (2.0 mm leads into 2.5 mm footprint)'),
    ('C104', 'Panasonic', 'EEU-FR1E101', 'STOCK', '100 uF 25 V FR (exceeds the 16 V marked; C104 can see ~14 V)'),
    ('C109,C110,C115,C116', 'Panasonic', 'EEU-FR1C101B', 'STOCK', '100 uF 16 V FR'),
    ('C107,C108,C195,C197,C200', 'Samsung', 'CL21A106KOQNNNF', 'STOCK', '10 uF 16 V X5R 2012'),
    ('C149,C152,C162,C166', 'Samsung', 'CL21B225KPFNNNE', 'STOCK', '2.2 uF 10 V X7R, 3V3 rails'),
    ('C151,C157,C158,C163', 'Walsin', '0805B103K500CT', 'STOCK', '10 nF 50 V X7R'),
    ('C153,C167,C179', 'Samsung', 'CL21A475KAQNNNE', 'STOCK', '4.7 uF 25 V X5R'),
    ('C192,C193', 'Murata', 'GCM21B5C2E332FX01L', 'STOCK', '3.3 nF 250 V C0G 1%'),
    # ---- semis, magnetics, misc
    ('D1', 'onsemi', 'SZMMSZ4699T1G', 'BUY', 'Q1 gate zener, user choice (Mouser 863-SZMMSZ4699T1G)'),
    ('D2', 'Diotec Semiconductor', '1N4007', 'STOCK', ''),
    ('F1', 'Littelfuse', '39515000000', 'BUY', 'TE5 395 series 5 A 125 V FAST-acting; 392 series is the time-lag version'),
    ('IC1', 'Analog Devices', 'LTC3260EDE#TRPBF', 'BUY', ''),
    ('IC2', 'Texas Instruments', 'TPS7A4901DRBR', 'STOCK', ''),
    ('IC3', 'Nisshinbo', 'NJW1195AV-TE1', 'STOCK', '3 in stock (inventory NJW1195A)'),
    ('J1,J12,J21,J14,J15,J17,J23', 'JST', 'B3B-XH-A(LF)(SN)', 'BUY', 'XH 3-way vertical'),
    ('J2,J18,J22', 'JST', 'B4B-XH-A(LF)(SN)', 'BUY', 'XH 4-way vertical'),
    ('J5,J9', 'JST', 'B8B-XH-A(LF)(SN)', 'BUY', 'XH 8-way vertical'),
    ('J8,J19', 'JST', 'B10B-XH-A(LF)(SN)', 'BUY', 'XH 10-way vertical'),
    ('J3,J4,J6,J7,J11', 'Molex', '09-65-2028', 'STOCK', 'KK 396 2-way vertical friction lock (14 in stock)'),
    ('J10,J16', 'Multicomp Pro', 'MC34631', 'STOCK', '2.54 mm 3-way header'),
    ('J20', 'Multicomp Pro', 'MC34629', 'STOCK', '2.54 mm 2-way header'),
    ('J13', 'Same Sky', 'UJ2-B-HR-G-TH', 'STOCK', 'USB-B right-angle; 1 in stock + 2 on order'),
    ('K1', 'TE Connectivity', 'SDT-S-112LMR2', 'STOCK', '1 in stock; LMR2 variant of the SDT-S-112LMR footprint part'),
    ('L1-L4', 'Wurth Elektronik', '7443631000', 'ON ORDER', 'WE-HCF 10 uH, 4 on order'),
    ('L5', 'Bourns', 'SRP6030WA-6R8M', 'STOCK', ''),
    ('L6', 'Bourns', 'SRR1050A-120Y', 'STOCK', 'only 1 in stock'),
    ('Q1', 'Diodes Incorporated', 'DMP4015SK3-13', 'STOCK', ''),
    # ---- resistors
    ('R1-R4', 'Susumu', 'RG2012P-153-B-T5', 'BUY', '15k 0.1% thin film (inventory 15k is 0.5%)'),
    ('R5-R8', 'Susumu', 'RG2012P-683-B-T5', 'BUY', '68k 0.1% thin film'),
    ('R9-R12', 'Susumu', 'RR1220P-272-D', 'STOCK', '2k7 0.5% thin film'),
    ('R13,R30', 'Stackpole', 'RMCF0805FT47K0', 'STOCK', ''),
    ('R14', 'Yageo', 'RC0805FR-0722KL', 'STOCK', ''),
    ('R15', 'Stackpole', 'RMCF0805FT30K0', 'STOCK', ''),
    ('R16-R19', 'Susumu', 'RR1220P-183-D', 'STOCK', '18k 0.5% thin film (PFFB)'),
    ('R20-R23', 'Susumu', 'RR1220P-202-D', 'STOCK', '2k 0.5% thin film'),
    ('R24,R25,R59,R77', 'Susumu', 'RR1220P-103-D', 'STOCK', '10k 0.5% thin film (R77 = PVDD sense)'),
    ('R26-R29', 'Stackpole', 'RPC2512JT1R00', 'STOCK', '1R 1.5 W 6332 Zobel'),
    ('R31,R33,R41,R49,R50,R76', 'Yageo', 'RT0805DRE07100KL', 'STOCK', '100k 0.5% thin film (feedback/sense dividers)'),
    ('R32', 'KOA Speer', 'RK73H2ATTD1372F', 'STOCK', ''),
    ('R34', 'Stackpole', 'RMCF0805FT5K23', 'STOCK', ''),
    ('R35,R80', 'KOA Speer', 'RK73Z2ATTD', 'STOCK', '0R'),
    ('R36,R44,R45', 'Bourns', 'CR0805-JW-4R7ELF', 'STOCK', ''),
    ('R37-R40,R43', 'Multicomp Pro', 'MCWR08W2R20FTL', 'STOCK', ''),
    ('R42', 'KOA Speer', 'RK73H2ATTD1783F', 'STOCK', ''),
    ('R46,R53,R112,R113', 'Susumu', 'RR1220P-101-D', 'STOCK', '100R 0.5% thin film'),
    ('R57', 'Stackpole', 'RMCF0805FT1K00', 'STOCK', ''),
    ('R58', 'Stackpole', 'RMCF0805FT2K20', 'STOCK', ''),
    ('R81', 'KOA Speer', 'RK73B2ATTE104J', 'STOCK', ''),
    ('R82,R83,R98,R99,R111', 'Yageo', 'RC0603FR-0710KL', 'STOCK', ''),
    ('R84,R85,R89-R91,R100,R101,R104', 'KOA Speer', 'RK73B1JTTD220J', 'STOCK', ''),
    ('R86', 'TT Electronics', 'ASC0805-470RFT5', 'STOCK', ''),
    ('R88', 'Stackpole', 'RMCF0805FT4K70', 'STOCK', ''),
    ('R92', 'Yageo', 'RC0603JR-072K2L', 'STOCK', ''),
    ('R114-R117', 'Yageo', 'RT0805FRE10220RL', 'STOCK', '220R 1% thin film'),
    ('R118,R119', 'Bourns', 'CR0805-JW-100ELF', 'STOCK', ''),
    ('R120,R122', 'Yageo', 'RC0805FR-07121KL', 'BUY', '121k 1% (LTC3260 ADJ)'),
    ('R121,R123', 'Yageo', 'RC0805FR-0724K9L', 'BUY', '24k9 1% (LTC3260 ADJ)'),
    # ---- ICs / modules
    ('U1,U2', 'Texas Instruments', 'OPA1656IDR', 'STOCK', '6 in stock'),
    ('U3', 'Texas Instruments', 'TPA3250DDVR', 'STOCK', 'only 1 in stock, no spare'),
    ('U4,U5', 'Texas Instruments', 'LMR51430XFDDCR', 'STOCK', ''),
    ('U6', 'Diodes Incorporated', 'AS7812AT-E1', 'STOCK', 'inventory "7812" (Diodes AS78xxA, TO-220); same IN/GND/OUT pinout as L7812'),
    ('U8,U15,U18', 'Texas Instruments', 'TPS7A2033PDBVR', 'STOCK', ''),
    ('U12', 'Microchip', 'ATTINY1614-SSN', 'STOCK', ''),
    ('U13', 'STMicroelectronics', 'USBLC6-2SC6', 'STOCK', ''),
    ('U14', 'Texas Instruments', 'ISOUSB211DPRQ1', 'ON ORDER', 'DPRQ1 on order; checked drop-in for DPR'),
    ('U16', 'Diodes Incorporated', 'AP7361C-33SP-13', 'ON ORDER', ''),
    ('U17', 'Espressif', 'ESP32-S3-PICO-1-N8R2', 'ON ORDER', ''),
    ('U19', 'Nexperia', '74LVC1G157GW', 'STOCK', ''),
    ('U21', 'Texas Instruments', 'TAD5242IRGER', 'ON ORDER', ''),
    ('Y1', 'Abracon', 'ASELJ-E-22.5792MHZ-L-R-T', 'ON ORDER', ''),
    ('Y2', 'Abracon', 'ASELJ-E-24.576MHZ-L-R-T', 'ON ORDER', ''),
]
MAP = {}
for rs, mfr, mpn, status, note in TABLE:
    for r in refs(rs):
        assert r not in MAP, r
        MAP[r] = (mfr, mpn, status, note)

NC = {'AMP': [(189.23, 185.42), (189.23, 187.96)],          # U3 OSC_IOP / OSC_IOM
      'CONTROL': [(308.61, 102.87)],                         # U12 PB2
      'ESP32_UAC2': [(251.46, 160.02)]}                      # U17 GPIO39
STUB = ('CONTROL', '(xy 302.26 102.87) (xy 308.61 102.87)')  # dangling wire on U12 PB2


def prop_block(name, value, x, y):
    return (f'\t\t(property "{name}" "{value}"\n\t\t\t(at {x} {y} 0)\n\t\t\t(show_name no)\n'
            f'\t\t\t(do_not_autoplace no)\n\t\t\t(hide yes)\n\t\t\t(effects\n\t\t\t\t(font\n'
            f'\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n')


def set_prop(blk, name, value):
    """Replace the value of an existing top-level property, or append a new hidden one."""
    pat = re.compile(r'(\n\t\t\(property "' + re.escape(name) + r'" )"[^"]*"')
    if pat.search(blk):
        return pat.sub(lambda m: m[1] + '"' + value + '"', blk, count=1)
    at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)', blk)
    # insert after the last top-level property block
    last = [m.end() for m in re.finditer(r'\n\t\t\(property "[^"]*" "[^"]*"\n(?:\t\t\t.*\n)*?\t\t\)\n', blk)]
    i = last[-1] if last else blk.index('\n', blk.index('(uuid')) + 1
    return blk[:i] + prop_block(name, value, at[1], at[2]) + blk[i:]


seen = set()
for sh in SHEETS:
    f = PRJ / f'{sh}.kicad_sch'
    t = f.read_text()
    out, pos = [], 0
    for m in re.finditer(r'\n\t\(symbol\n', t):
        s = m.start() + 1
        e = t.index('\n\t)\n', s) + 4
        blk = t[s:e]
        ref = re.search(r'\n\t\t\(property "Reference" "([^"]+)"', blk)[1]
        if ref.startswith('#') or ref == 'TP1' or re.fullmatch(r'H\d+', ref):  # mounting holes / test pad: no part
            continue
        if ref not in MAP:
            raise SystemExit(f'no entry for {ref} in {sh}')
        mfr, mpn, _, _ = MAP[ref]
        nb = set_prop(blk, 'Manufacturer_Name', mfr)
        nb = set_prop(nb, 'Manufacturer_Part_Number', mpn)
        if re.search(r'\n\t\t\(property "MPN" ', nb):
            nb = set_prop(nb, 'MPN', mpn)
        if ref == 'IC3':
            nb = set_prop(nb, 'Mouser Part Number', '')
            nb = set_prop(nb, 'Value', 'NJW1195A')
            nb = set_prop(nb, 'Footprint', 'NJW1194:SOP65P760X145-32N')
        if ref == 'Q1':
            nb = set_prop(nb, 'Footprint', 'Custom:DMP4015SK313')
        out.append(t[pos:s] + nb)
        pos = e
        seen.add(ref)
    t = ''.join(out) + t[pos:]
    if sh == STUB[0] and STUB[1] in t:  # already removed on a re-run
        a = t.index(STUB[1])
        s = t.rfind('\n\t(wire\n', 0, a) + 1
        e = t.index('\n\t)\n', a) + 4
        t = t[:s] + t[e:]
    for x, y in NC.get(sh, []):
        u = uuid.uuid5(uuid.NAMESPACE_URL, f'kicad:TPA3250PFFB:{sh}:nc:{x}:{y}')
        if f'(no_connect\n\t\t(at {x} {y})' in t:  # already placed on a re-run
            continue
        k = t.index('\n\t(no_connect\n') + 1 if '\n\t(no_connect\n' in t else t.index('\n\t(wire\n') + 1
        t = t[:k] + f'\t(no_connect\n\t\t(at {x} {y})\n\t\t(uuid "{u}")\n\t)\n' + t[k:]
    f.write_text(t)
missing = set(MAP) - seen
print('symbols updated:', len(seen), '| table refs not found:', sorted(missing))
