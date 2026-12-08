# Listing images: captions

1. **01_both_channels_0dBFS_1kHz.png**: Both channels at full scale (0 dBFS), 1 kHz. The left and right traces lie on top of each other: 2.04 / 2.05 Vrms.
2. **02_distortion_notch.png**: Harmonic distortion at full scale, measured with a calibrated twin-T notch analyser. Left −98 dB (0.0012 %), right −95 dB (0.0019 %). TI's datasheet figures are shown for comparison.
3. **03_square_wave_1kHz.png**: 1 kHz square wave, both channels. The symmetrical ringing before and after each edge comes from the DF1704's linear-phase 8× digital filter. It is normal.
4. **04_spectrum_right_direct_optional.png** (optional): Right-channel spectrum at 0 dBFS, measured directly through the audio interface. The interface's own distortion limits this view; see image 2 for the DAC's figures. Small lines at exact 1 kHz multiples and 50 Hz come from the test bench's USB ground loop.
