# eBay listing draft: PCM1704 / DF1704 DAC board

**Status:** draft, updated 2026-12-08 with the **board for sale's** own measurements (`sale-board/SCOPE_RESULTS.md`). The figures below are its own; none come from the keeper.

**Still in [square brackets]:** items Tom must confirm.

Open points to decide before listing (not part of the listing text):
- **No-clock supply current.** With no I²S clocks the DF1704 draws at least 75 mA extra on +5VDF (+15 V rose to about 155 mA). Both boards do it. It is not documented by TI, and it may exceed the DF1704's 300 mW absolute maximum. This is unresolved, and the listing text below states the current as measured. Decide whether to investigate first, or to sell with the warning.
- **Right-channel H2 and low-level error.** Right H2 is −95 dB against left −112 dB. Right low-level linearity is +1.0 dB at −90 dBFS, against the datasheet's ±0.5 dB. Both are stated below as measured.
- **The 5-minute 192 kHz re-sync watch and the soak test** are not done yet.
- The no-clock output DC (about −0.24 V) was measured on the keeper, not on this board (`watch_step.py` not run).

---

**Title (80 characters max):**
PCM1704 x2 + DF1704 R-2R DAC board, I2S input, 24-bit/96 kHz, tested, measured

---

**Description**

Hand-built multibit DAC board using two Burr-Brown PCM1704U sign-magnitude R-2R DACs (one per channel), driven by a DF1704 8× oversampling digital filter. Designed in KiCad, built on a 4-layer PCB with a solid ground plane, and individually bench-tested. Full measurements are below.

The PCM1704s are **standard grade (PCM1704U, not -J or -K)**. [Same production batch / matching date codes? confirm from the chips]

**Design**
- 2 × PCM1704U (one per channel), DF1704 digital filter in 24-bit I²S mode.
- I/V conversion: OPA1611 per channel. 3rd-order Butterworth output filter (OPA1612), −0.07 dB at 20 kHz by design.
- Local low-noise regulation: LT3042 / LT3094 for the DAC ±5 V rails, with separate rails for the DACs and the digital section. LM317 / LM337 pre-regulators.
- Buffered I²S input (74LVC Schmitt/buffer with power-off protection). The I²S source can stay powered while the DAC is switched off.
- ATtiny1614 microcontroller configures the DF1704 at power-up.
- Output: 2.0 Vrms single-ended, DC-coupled (no output capacitors).
- Board size 90 × 90 mm, 4 mounting holes.

**Connections** (all JST XH, 2.5 mm pitch)
- Power: ±15 V DC, 3-pin (+15 V / GND / −15 V). A clean linear supply is recommended.
- I²S input: 6-pin. 1 MCLK, 2 BCK, 3 DATA, 4 LRCK, 5 GND, 6 GND. 3.3 V logic.
- Audio output: 3-pin. 1 Right, 2 GND, 3 Left.

**Power supply**
- About **80 mA per rail** at ±15 V with an I²S source connected.
- **With no I²S clocks** (source unplugged or off), the DF1704 draws more: about **155 mA on +15 V**. Use a supply rated for at least **200 mA per rail**. A supply with current limiting below this may look like a fault at switch-on when no source is connected.

**Source requirements, please read**
- The source must be the I²S **master** and supply MCLK at 256 fs or 512 fs. Tested with an XMOS XU208 USB-to-I²S board (22.5792 / 24.576 MHz MCLK) and a PCM2706 USB board (16-bit, 44.1/48 kHz).
- **Sample rates 44.1, 48, 88.2 and 96 kHz.** The DF1704 is specified to 96 kHz. **Set your player or streamer to 96 kHz maximum.**
  - At 176.4/192 kHz the board still plays at the correct pitch, but it drops every other sample.
  - Any content in the recording above 48 kHz then folds down into the audio band at nearly full level (measured).
  - DSD is not supported.
- **The output is DC-coupled, and there is no output mute.**
  - Measured switch-on transient: a pulse of up to **+0.8 V** lasting about 14 ms.
  - Measured switch-off transient: up to **+2.9 V**, decaying over about 10 ms. That is about the size of a full-scale peak.
  - **Switch the DAC on before your amplifier, and switch the amplifier off first.** Use a preamp or amplifier with AC-coupled inputs.

**Measured performance (this board)**

| | Left | Right | PCM1704 datasheet, for comparison |
|---|---|---|---|
| Output level, 0 dBFS, 1 kHz | 2.05 Vrms | 2.06 Vrms | — (design: 2.01 Vrms) |
| Channel balance | within 0.1 dB | | |
| Frequency response, 20 Hz – 20 kHz | +0.13 / −0.27 dB | +0.05 / −0.22 dB | |
| **THD, 0 dBFS, 1 kHz (H2–H9)** | **−98 dB (0.0012 %)** | **−95 dB (0.0019 %)** | THD+N: U grade 0.0025 % typ / 0.0030 % max; J grade 0.0015 % typ; K grade 0.0008 % typ |
| Low-level linearity, 997 Hz, 24-bit | ±0.2 dB down to −90 dBFS | ±0.2 dB down to −80 dBFS; +1.0 dB at −90 dBFS | ±0.5 dB at −90 dB |
| Channel separation, 1 kHz | better than 100 dB | better than 100 dB | |
| DC offset, digital silence | 5.8 mV | 11 mV | |

- **Sample-rate switching:** 44.1 / 48 / 88.2 / 96 kHz were all tested, including switching between rate families without a power cycle. Level and THD were identical at every rate.
- **Heat:** after 30 minutes at −1 dBFS in open air, all regulators and ICs were just warm to the touch.

**About the THD figures:**
- These are harmonic distortion only (H2–H9). They were measured through a calibrated twin-T notch filter, which removes the 1 kHz tone so the harmonics can be read below the audio interface's own −95 dB floor. Each harmonic is corrected using a calibration tone at its own frequency.
- TI's figures are THD+N measured on a Shibasoku analyser (30 kHz low-pass), so the comparison is indicative, not exact. The PCM1704's own noise is about 120 dB down, so at full scale its THD+N and THD are nearly the same.
- On that basis:
  - The left channel is better than the U grade's typical figure, close to the J grade's typical.
  - The right channel is between the J grade's typical and maximum figures.
  - The right channel's distortion is mainly second harmonic (−95 dB); the left's is mainly 5th and 7th.

**How it was measured:** REW with a Behringer UCA222 through a 2:1 attenuator, a twin-T notch analyser for the harmonics, a Hanmatek DOS1102 oscilloscope, and a battery multimeter. The spectrum plot and measurement screenshots are in the photos. The spectrum plot also shows small spurs at exact 1 kHz multiples and 50 Hz; these come from the test bench's USB ground loop, not from the DAC.

**What you get**
- 1 × assembled and tested DAC board.
- [Mating JST XH leads? yes/no]

**Not included:** power supply, I²S source, case.

This is a hobbyist-built board, not a commercial product. It is sold as a tested, working board. It needs some experience to connect: correct supply polarity, a suitable supply, and an I²S master source. Please ask if you have any questions before buying.
