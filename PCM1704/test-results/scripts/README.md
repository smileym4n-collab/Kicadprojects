# PCM1704 DAC — bench test scripts

These are the scripts used for the keeper board's tests in `../RESULTS.md`. Use them to repeat the run on the board for sale.

## Folders

| Path | What it does |
|---|---|
| `rew/run_all.py` | Runs the whole REW sequence in one go: channel map, level, THD sweep, low-level linearity, sample rates, bench spurs and spectrum charts. |
| `rew/rew.py`, `rew/spec.py` | REW REST API helpers, plus FFT peak and floor readers. |
| `rew/set24.swift`, `rew/fmt.swift` | Set the XU208's rate *and* 24-bit format, and read them back (CoreAudio). `run_all.py` compiles them into `rew/build/` on first use. |
| `rew/plot.swift` | Draws the clean spectrum chart (REW's own image export includes overlays). |
| `scope/` | Hanmatek DOS1102 scripts for Tests 5, 6 and 7 (frequency response, DC/noise, crosstalk), plus `watch_step.py` (captures the DC step when the source connects). |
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

**What the script checks:**
- It stops if the level at the UCA222 is above −1.5 dBFS. That would mean the attenuator leads aren't fitted and the input is about to clip.
- It warns if playing L does not land on the UCA222's input 1.
- It sets the XU208 to 24-bit at every rate and confirms the format, then records it in the rate table.

**Things to know:**
- **The test tone is 997 Hz, not 1 kHz.** With the UCA222 connected, the bench has spurs at every 1 kHz multiple (ground loop via USB). They land on 1 kHz harmonics and make THD look worse than it is.
- **macOS can silently put the XU208 back to 16-bit**, for example after a rate change in Audio MIDI Setup. A 16-bit stream makes the −100 dBFS linearity tone vanish. The script sets 24-bit explicitly.
- **THD+N (about −74 dB) is the UCA222's noise floor**, not the DAC's.
- **THD at 0 dBFS** includes the UCA222's own −94.8 dB.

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
