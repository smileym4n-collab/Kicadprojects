# PCM1704 DAC — bench test scripts

These are the scripts used for the keeper board's tests in `../RESULTS.md`. Use them to repeat the run on the board for sale.

## Folders

| Path | What it does |
|---|---|
| `rew/notch.py` | Twin-T notch harmonic measurement in two steps (`tune` at ×1, `measure` at ×121), with per-harmonic path-gain calibration. Takes `--source` like `run_all.py`. |
| `rew/run_all.py` | Runs the whole REW sequence in one go: channel map, level, THD sweep, low-level linearity, sample rates, bench spurs and spectrum charts. `--source xu208` (default) or `--source pcm2706`. |
| `rew/rew.py`, `rew/spec.py` | REW REST API helpers, plus FFT peak and floor readers. |
| `rew/set24.swift`, `rew/fmt.swift` | Set the source's rate *and* bit depth (24-bit XU208, 16-bit PCM2706), and read them back (CoreAudio). `run_all.py` compiles them into `rew/build/` on first use. |
| `rew/plot.swift` | Draws the clean spectrum chart (REW's own image export includes overlays). |
| `scope/` | Hanmatek DOS1102 scripts for Tests 5, 6 and 7 (frequency response, DC/noise, crosstalk), plus `watch_step.py` (captures the DC step when the source connects). |
| `scope/cap.py`, `scope/delay.py` | General capture with a sine fit (`cap.py <wav> <CH1 V/div> <CH2 V/div> <timebase> <label>`; env `PROBE=1,10` for the probe ratios, `F0` for the tone frequency), and the inter-channel delay at 10 kHz. Used for the board for sale's Tests 1, 3, 4 and 5 (`../sale-board/SCOPE_RESULTS.md`). |
| `gen_signals.py` | Regenerates the WAVs in `../../test-signals/`: `python3 gen_signals.py ../../test-signals`. |

## REW run (about 25 minutes)

**Set-up:**
1. XU208 → DAC J5. DAC J1 → attenuator leads → UCA222 line in. J1 pin 1 (right, U1) goes to the R input, J1 pin 3 (left, U2) to the L input.
2. REW open at 48 kHz, with its API server started (Preferences → API → Start server).
3. The XU208's macOS volume at 0 dB (the script does not change it).

**Run:**
```bash
cd test-results/scripts/rew && python3 run_all.py ../../sale-board
```

The results go into `results.json`, `summary.md` and two spectrum PNGs. To repeat one part, use `--only thd` (choices: `map,level,thd,lin,rates,spurs,spectrum`); earlier results in the same folder are kept.

### With the PCM2706 instead of the XU208

```bash
cd test-results/scripts/rew && python3 run_all.py ../../sale-board --source pcm2706
```

- The PCM2706 is 16-bit and 32–48 kHz only. The script sets it to 16-bit and switches REW's dither to 16-bit TPDF. With 24-bit dither, a 16-bit stream loses the −100 dBFS linearity tone, as happened on the keeper's first run.
- **`rates` only covers 44.1 and 48 kHz** (switching back and forth). Repeat it with the XU208 later for 88.2/96 kHz: `--only rates`.
- **`lin` below about −90 dBFS reads the dither noise** as well as the tone. Use the "above floor" column. Repeat it with the XU208 before quoting linearity in the listing.
- **THD at 0 dBFS is fine at 16-bit.** On the keeper board it matched the 24-bit run to within 0.6 dB.
- `summary.md` lists which source ran each test, so a later XU208 run of one test (`--only rates,lin`) replaces just that test.
- **If the PCM2706 isn't found,** the script lists REW's output devices. Pass part of the right name with `--out-dev` (it assumes the name contains "USB Audio DAC"). It refuses a match that is the UCA222 itself.

**What the script checks:**
- It stops if the level at the UCA222 is above −1.5 dBFS. That would mean the attenuator leads aren't fitted and the input is about to clip.
- It warns if playing L does not land on the UCA222's input 1.
- It sets the XU208 to 24-bit at every rate and confirms the format, then records it in the rate table.

**Things to know:**
- **The test tone is 997 Hz, not 1 kHz.** With the UCA222 connected, the bench has spurs at every 1 kHz multiple (ground loop via USB). They land on 1 kHz harmonics and make THD look worse than it is.
- **macOS can silently put the XU208 back to 16-bit**, for example after a rate change in Audio MIDI Setup. A 16-bit stream makes the −100 dBFS linearity tone vanish. The script sets 24-bit explicitly.
- **THD+N (about −74 dB) is the UCA222's noise floor**, not the DAC's.
- **THD at 0 dBFS** includes the UCA222's own −94.8 dB.

## Board for sale: full test sequence

Run these in order. Record the results in `../sale-board/`, which `run_all.py` creates.

| # | Test | Tools | Notes |
|---|---|---|---|
| 0 | Visual check after IPA cleaning; rails ±8 V, +5 V, −5 V, +5VDF, +3V3; supply current | Multimeter, bench supply | **Judge the supply current with an I²S source connected and sending MCLK.** With a source: about 80 mA per ±15 V rail (sale board, 2026-12-05). With no MCLK the DF1704 draws at least 75 mA extra (both boards do it). On the sale board that pushed +15 V into a 143 mA current limit and looked like a short. The XU208 can be on or off (the receive buffers are I<sub>OFF</sub>-protected) |
| 1 | DC offset at J1, both channels, with digital silence playing | Battery multimeter | Keeper board: +9 / +25 mV |
| 2 | No-source DC and the step when the source connects | `scope/watch_step.py` | Keeper board: about −0.24 V, stepping cleanly to the normal offset |
| 3 | Channel map, level, THD vs level, linearity, sample rates, spurs, spectrum | `rew/run_all.py ../../sale-board` | About 25 minutes. Needs the attenuator leads. With the PCM2706, add `--source pcm2706`, then repeat `--only rates,lin` with the XU208 later |
| 4 | Frequency response, −60 dBFS waveform, crosstalk | `scope/t5.py`, `t6.py`, `t7.py` | PCM2706 source with the test WAVs |
| 5 | **Harmonics below the UCA222 floor**, using the twin-T notch analyser (stripboard v1, about 58 dB null near 1026 Hz) | `rew/notch.py` | One channel at a time, 0 dBFS. DAC J1 (one channel) → notch input; notch output → UCA222 input 1. Add `--source pcm2706` if using it. See *Notch measurement* below |
| 6 | 192 kHz behaviour | See the next section | Optional; for information only |
| 7 | Soak: 1 hour of music, about 5 power cycles, about 5 source replugs | Ears and scope | Confirms it always comes back up |

## Notch measurement (`rew/notch.py`)

**Set-up:**
- XU208 → DAC.
- One DAC output channel → notch analyser input, with no attenuator; the analyser takes the full 2 Vrms.
- Notch output → UCA222 input 1.
- REW at 48 kHz with the API server started.

```bash
cd test-results/scripts/rew
python3 notch.py tune    ../../sale-board --ch L      # analyser at x1 (JP1, JP2 open)
python3 notch.py measure ../../sale-board --ch L      # analyser at x121 (JP1, JP2 fitted)
```

Then repeat both steps with `--ch R` and the other output.

**What it does:**
- **`tune`**
  - Sweeps the tone across 950–1150 Hz in 4 Hz steps, then refines to about 0.05 Hz.
  - Estimates the null depth against a pass-band reference at 10 × f<sub>null</sub>.
  - Warns if x121 would push the residual near clipping.
- **`measure`**
  - Re-touches the null at high gain, then takes a 128k FFT with 16 averages of the residual.
  - Calibrates the path gain at each harmonic frequency (2f … 9f) with a −50 dBFS tone, then corrects every harmonic by its own gain.
  - Writes `notch_L.json` / `notch_R.json` and `notch_summary.md`.

**Things to know:**
- **Change the gain jumpers only while the tone is stopped.** The script stops the tone before each prompt.
- **`--yes`** skips the "press Enter" prompts if the gain is already set.
- **Floor-limited harmonics:** any harmonic less than 6 dB above the local floor is marked "≤" and left out of the THD sum.
- **v1 analyser limits:** the stripboard v1 uses PET capacitors and has a 58 dB null. Treat results around −120 dB as possibly the analyser's own.
- **With the PCM2706 (`--source pcm2706`):** the 16-bit dither noise is spread across the whole spectrum, so in a 128k FFT it sits far below the harmonics. The result is still useful, but prefer an XU208 run for the listing figures.
- **First hardware run 2026-12-08** (board for sale, v1 stripboard notch, about 53 dB null at 1020 Hz). The notch output went to the UCA222 through a 10k/10k attenuator lead: fine, because the per-harmonic calibration includes it, and it protects the UCA222 input.
- **Non-interactive use:** run with `--yes` and change the jumpers between the `tune` and `measure` runs.
- **Power-up order:** connect the notch output to the UCA222 only after the DAC and notch are powered and settled. At ×121 the DAC's power-off pulse would drive the notch output hard.

## 192 kHz out-of-spec check (board for sale only; not yet scripted)

The DF1704 is specified for 32–96 kHz only. The XU208 will still send 176.4/192 kHz if the player asks: Volumio's Tidal Connect did so on the keeper board, and music sounded normal. At 192 kHz the 24.576 MHz MCLK is only 128 f<sub>S</sub>, which is not a supported ratio, and the datasheet does not say what happens. The likely explanation is that the DF1704 locks as 96 kHz / 256 f<sub>S</sub> and keeps every other sample. That would preserve 0–48 kHz but fold anything at *f* = 48–96 kHz down to 96 − *f*. This is unverified. Test it on the board for sale (the keeper board is left as is):

1. **MCLK ratio:** scope J5 pin 1 (SCK) at 96 kHz and at 192 kHz and record the frequency, to confirm 24.576 MHz both times (128 f<sub>S</sub> at 192 kHz).
2. **In-band behaviour:** a 997 Hz tone at 192 kHz / 24-bit. Check that the pitch is exact, then compare the level, THD and spectrum with the 96 kHz run. Leave it running for 5 minutes and look for re-sync glitches: skirts or bursts in the spectrum, dropouts on the scope.
3. **Folding test:** 192 kHz files with a single tone at −20 dBFS at 77, 85 and 90 kHz. If the DF1704 is dropping samples, they appear at 19, 11 and 6 kHz on the UCA222. If nothing appears, the decimation theory is wrong. Also scope J1 for anything near the original frequency.
4. **176.4 kHz:** repeat steps 2 and 3 (the MCLK is then 22.5792 MHz, again 128 f<sub>S</sub>).

Open questions for when this is scripted:
- Playing at 192 kHz while the UCA222 captures at 48 kHz may need a separate `afplay` (XU208 as the default device) rather than REW's generator.
- `gen_signals.py` needs 192 and 176.4 kHz outputs.

Whatever the result, the listing says 44.1–96 kHz and tells buyers to cap the source at 96 kHz.

## Scope scripts

They need pyusb and Homebrew libusb. Homebrew Python is externally managed, so use a venv:

```bash
python3 -m venv ~/.venvs/scope && ~/.venvs/scope/bin/pip install pyusb
```

Then run each script from a folder where its BMP/JSON output can go. For example:

```bash
~/.venvs/scope/bin/python test-results/scripts/scope/t5.py
```

They play the test WAVs with `afplay`, so the source must be the Mac's **default** output device.

**Set the PCM2706 to 44.1 kHz, 2 channels, before scope tests.** The test WAVs are 44.1 kHz:
- At 48 kHz, macOS resamples them and 20 kHz reads about −7 dB.
- The PCM2706 also offers a **mono** 16-bit format. In mono, its I²S carries the left channel in both halves of the frame and never the right. This shows up as a one-sample offset between channels.

Use `rew/build/set24 44100 16 "usb audio dac"`, which now always chooses the stereo format and prints `ch 2`.
