# ESP32 firmware handoff — TPA3126 Rev D

Replace the PCM5122 driver on the **TAD5112IRGER board revision**. The existing PCB layout still uses the PCM5122. Apply this configuration to hardware built or reworked for Rev D. The TAD5112 volume registers reset to **0 dB**, and the amplifier input divider has been removed. Keep the amplifier shut down until the DAC configuration, crossover and volume limits are valid.

## Board connections

| Function | ESP32 connection |
|---|---|
| DAC I²C | SDA GPIO21, SCL GPIO19. Use **7-bit address 0x50**. |
| DAC I²S | ESP32 clock master. BCLK GPIO26, LRCK GPIO25, data out GPIO13. Standard Philips I²S, two 32-bit slots, BCLK = 64 × sample rate. At 48 kHz this is 3.072 MHz. |
| Audio routing | Left → OUT1P/M → tweeter J17. Right → OUT2P/M → woofer J16. Preserve the active-speaker DSP routing. |
| Amplifier | GPIO27 SDZ low = shutdown. GPIO23 MUTE high = mute. GPIO35 FAULTZ low = fault. |
| User volume and rail sense | GPIO34 reads the volume pot. GPIO36 reads PVDD/11. GPIO18 is spare. Remove PCM5122 XSMT handling. |

## DAC initialization

Use page 0. The table adapts TI’s stereo differential line-output example for the board’s I²S framing. **Program register 0x29 explicitly.** Its reset value 0x21 selects left slot 1. Ordinary stereo I²S carries the woofer sample in **right slot 0**, selected by 0x30. [TI TAD5112 datasheet, Tables 7-25, 7-39 and 7-40 and §8.2.5](https://www.ti.com/lit/ds/symlink/tad5112.pdf)

| Order | Register ← value (hex) | Action |
|---|---|---|
| 1 | 00 ← 00, 01 ← 01 | With SDZ low and MUTE high, wait at least 2 ms after DAC supplies settle. Select page 0, software-reset, then wait at least 1 ms. |
| 2 | 00 ← 00, 02 ← 09 | Select page 0 again and wake with internal DREG and VREF enabled. Wait at least 2 ms. |
| 3 | 1A ← 70, 28 ← 20, 29 ← 30 | Select 32-bit I²S. Assign DAC1 to left slot 0 and DAC2 to right slot 0. Start with zero samples on I²S. |
| 4 | 64 ← 20, 65 ← 20, 66 ← 20, 6B ← 20, 6C ← 20, 6D ← 20 | Select differential operation and line drive on all four output pins. |
| 5 | 67 ← 00, 6E ← 00, then 76 ← 0C, 78 ← 40 | Mute both digital channels before enabling both outputs and powering the DAC. |

With silent I²S running, load the crossover and limit settings, write and read back both bounded channel volumes, and verify the slot assignments, output enables and FAULTZ. Raise SDZ, wait **at least 50 ms**, release MUTE, then ramp audio up from silence. On an I²C failure, readback mismatch, DAC reset or amplifier fault, assert MUTE and take SDZ low. Repeat initialization before resuming. On normal shutdown, ramp down and mute before taking SDZ low and stopping clocks.

## Volume and clipping

Use **0x67 for the tweeter and 0x6E for the woofer**. Code 0 is mute. Codes 1–201 cover −100 to 0 dB in 0.5 dB steps. Higher codes increase gain. **0xB1 is −12 dB** and is the initial dummy-load commissioning ceiling. Apply the ceiling in the final volume-write path so a pot, remote command, saved setting or source change cannot bypass it. Keep DSP headroom through the crossover and EQ to avoid clipping before the DAC.

The DAC delivers nominally 2 Vrms differential at unity volume. With the amplifier at 20 dB gain, that requests about 20 Vrms from a board rated for 19 V maximum DC input. The existing **15 W into 4 Ω** target is **7.75 Vrms** at the speaker connector, approximately −8.2 dB nominal DAC volume. Calibrate each channel on a 4 Ω dummy load using an in-band sine and a differential measurement across the two speaker terminals. Use the lower of the driver-specific limit and the measured clean-output limit at the actual PVDD. The tweeter needs its crossover and its own power limit. The 15 W figure is a board capability target. [TI TPA3126D2 datasheet](https://www.ti.com/lit/ds/symlink/tpa3126d2.pdf)

**Acceptance checks.** With dummy loads, play left-only and right-only tones and confirm J17 and J16 respectively. Verify cold boot, maximum stored volume and I²C failure keep the amplifier muted until initialization succeeds. Check the ceiling at 19 V and the lowest intended operating rail before connecting drivers. These register settings and levels have been checked against the schematic and datasheet. Hardware playback and clipping measurements are pending.
