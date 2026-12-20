# Electronic Music Codex

A local Codex skill for composing, arranging and finishing electronic instrumentals.
It includes an editable psybient sketch, a drum processor, a stereo pad reverb and an audio self-test.

## Install

You need Git, Codex and Python 3.10 or newer for this installation method.
Run these commands in a macOS or Linux shell to install the skill and its Python dependencies.

```sh
git clone https://github.com/prp-e/electronic-music-codex.git "${CODEX_HOME:-$HOME/.codex}/skills/electronic-music-codex"
cd "${CODEX_HOME:-$HOME/.codex}/skills/electronic-music-codex"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/check.py
```

Restart Codex so the new skill appears in the picker.
FFmpeg and FFprobe are optional for export and loudness checks.
The bundled scripts use NumPy, SciPy and SoundFile and can run offline after setup.

## Try it in Codex

> Use $electronic-music-codex to write a four-minute instrumental in D minor with a slow ambient opening, a deep electronic groove and a quiet ending.

> Use $electronic-music-codex to soften my drum stem and give my pads a long stereo decay while preserving the original arrangement.

## Render a sketch

Run the following command from the skill folder with a new destination path.

```sh
.venv/bin/python scripts/sketch.py "$HOME/Music/first-sketch" --bpm 92
```

The renderer writes a 32-bar stereo sketch and four synchronized 24-bit WAV stems at 48 kHz.
The example cycles through Dm, B♭, F and Am with staggered drum entrances and a quieter final passage.
Once the drums enter, the kick lands on every quarter note, the snare joins on beat three and the closed hats enter on the offbeats.
The sketch keeps each drum voice at a fixed level and stereo position without automatic fills.
The self-test checks the programmed positions of all 180 drum hits and the rendered kick and hat attacks.
Edit a project copy of the renderer to create a different score or arrangement.

## Process your own stems

Use isolated mono or stereo sources at 22050 Hz or above.

```sh
.venv/bin/python scripts/finish.py drums kit.wav soft-kit.wav --wet 0.18
.venv/bin/python scripts/finish.py pads pads.wav drone.wav --wet 0.62
```

The drum effect combines soft saturation, high-frequency roll-off and a short room while the pad effect uses two overlapping decay times.
Both commands write stereo floating-point WAV files and refuse to overwrite existing files.
The default output length matches the input so that stems remain synchronized.
Use the optional `--tail` argument to append up to 15 seconds for reverb decay.
Check levels before playback because floating-point output can exceed full scale.

## Production guide

[SKILL.md](SKILL.md) covers reference comparisons, chord voicing, an 88-bar arrangement, bass and kick separation, effects automation and mastering checks.
The repository contains original synthesis code and excludes commercial recordings and sample packs.
