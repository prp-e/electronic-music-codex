---
name: electronic-music-codex
description: Compose, arrange, revise, mix and master original electronic instrumentals, especially psybient, ambient, downtempo and synthwave tracks with evolving pads, electronic drums and melodic sequences.
---

# Electronic Music Codex

## Installation requirements

Use Codex with local shell access for rendering and a writable project directory for audio.
Run the bundled scripts with Python 3.10 or newer, NumPy, SciPy and SoundFile.
From the skill directory, create a virtual environment with `python3 -m venv .venv` and install dependencies with `.venv/bin/python -m pip install -r requirements.txt`.
Use the environment’s Python interpreter in place of `python` in the commands below.
Install FFmpeg with FFprobe for the optional loudness, encoding and format checks.
The sketch and effects run offline without API keys, plugins, samples or model downloads.
Use an existing compatible environment or install libsndfile if the platform lacks a SoundFile wheel with that library.
Run `python scripts/check.py` to test silence, reverb decay, timing and stem reconstruction.

## Establish the brief

Identify the requested duration, mood, tempo, key, chord order, instrumental palette and delivery formats.
For revisions, start from the preferred mix and preserve approved notes, timing and timbres unless the requested edit changes them.
Keep the original render, editable score, random seed, dry stems and effects settings in a versioned work directory.
When other local production tools are available, use them for their strengths and exchange time-aligned WAV stems and MIDI between stages.
Use local synthesis by default and keep external reference recordings separate from the material being rendered.

## Compare by ear and by measurement

Compare an authorized reference with the current mix at matched loudness over corresponding musical sections.
Listen for the element carrying the pulse, the length of bass notes, the depth of the lead and the space between phrases.
Measure stereo correlation, low-frequency mono compatibility, band energy, crest factor and integrated loudness before deciding which differences matter.
Treat a short preview as evidence about that passage only.
State which excerpts were auditioned and distinguish listening from meter readings when reporting results.

## Write the arrangement

Run `python scripts/sketch.py work/sketch --bpm 92` with a fresh output directory to hear a deterministic starting point.
Copy the scripts into the project before editing the chord voicings, motif, bar ranges or synthesizers for a new piece.
Translate a time limit into bars with `seconds = bars × beats_per_bar × 60 / BPM + tail`.
For a four-minute psybient brief, try 88 bars of 4/4 at 92 BPM with a short final decay.
One tested progression holds Dm, B♭, F and Am for two bars each and repeats the cycle eleven times.
Voice adjacent chords around common tones and rewrite the sub, arpeggio and replies against the new roots when reharmonizing.
Check each chord boundary for sustained clashes, especially after pitch shifting or adding long delays.
For synthwave, try a more immediate backbeat, octave bass and a brighter answering lead while retaining the same contrast between sections.

## Build a gradual psybient arc

Use the following zero-based bar offsets as an optional full-length arrangement independent of the shorter sketch.

- At 0, fade in detuned pads with slow filter movement and a distant harmonic layer.
- At 12, start a rounded kick on every quarter note and keep it steady until the kick section ends.
- At 16, add a short synthesized snare on beat three.
- At 20, place a closed hat halfway between successive kicks.
- At 24, bring forward a three-note call and let a softer synth answer in the gaps.
- At 40, thin the sequence and bass articulation while a quiet pulse continues.
- At 56, open the filter and change the syncopation or register so the peak has a distinct identity.
- Between 68 and 76, withdraw percussion in stages and extend the last melodic echoes.
- Through 88, leave a sustained pad and let the last chord decay without an abrupt cut.

## Keep the pulse steady

For calm psychill and atmospheric psybient, default to a straight grid with fixed velocity and pan for each drum voice.
Reserve drum swing, timing jitter, ghost notes, fills and rolls for explicit requests.
Let the piano breathe around the beat and develop the arrangement through voicing, texture and dynamics.
Calculate each drum onset from its absolute beat using `round(beat_position * 60 * sample_rate / BPM)` to prevent cumulative rounding drift.
For a timing repair, compare the drum events with the grid and inspect the rendered attacks for leading silence or effect latency.
When correcting only percussion, reuse the approved non-drum stems and verify that their audio is unchanged before mastering.
Audition the solo drum stem and the full mix across a section change to catch stray hits and echoes that sound like extra beats.

## Design the sound

Build the kick from a decaying sine with a rapid downward pitch envelope and use a shorter noise burst for the snare.
Let sustained sub notes fill the spaces between kicks and add a restrained second harmonic for small speakers.
Start with a kick-triggered bass dip recovering over roughly 150 to 220 milliseconds and adjust it against the groove.
Keep bass centered below about 120 Hz and investigate masking before cutting either instrument.
Move the brightest resonant sequence behind the lead when its filter sweep dominates the melody.
Try alternating dotted-eighth echoes at three quarters of a beat and quieter half-beat replies with filtered feedback.
Create granular pad movement from windowed fragments of the pitched source with overlapping envelopes, subtle detuning and independent stereo placement.
Keep noise swells on a separate return so they can be reduced without dulling the hats.

## Finish isolated stems

Run `python scripts/finish.py drums dry-drums.wav soft-drums.wav --wet 0.18` for gentle saturation, a parallel roll-off near 5850 Hz and a short filtered room.
Preserve the kick fundamental and check that the softened snare leaves the offbeat hats audible.
Run `python scripts/finish.py pads dry-pads.wav long-pads.wav --wet 0.62` for a stereo drone with 48 ms of pre-delay.
The pad return decays over about 10.8 seconds in the low mids and 6.3 seconds in the upper band.
Automate the return toward 0.8 in exposed passages and 0.45 in busy sections when chord changes become cloudy.
The wet control scales the return while the processed direct signal remains present.
Replace the original stem with the processed result and keep all files aligned from sample zero.
Use `--tail 6` only when the extra seconds fit the brief and pad the remaining stems to match.
When a constant hiss intrudes, mute the noise generator and its sends before applying broadband EQ.
Lower individual transition swells separately and audition the opening, busiest section and ending again.

## Mix and deliver

Print separate drum, bass, atmosphere, sequence, melody and shared effects buses for a full session.
Sum them at unity and compare the result with the premaster before any final limiting.
Use `ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null -` to inspect integrated loudness, loudness range and true peak.
For spacious psybient, start near −15 LUFS integrated with a limiter ceiling near −1.6 dBTP and adapt to the requested destination.
Preserve intentional dark tones and dynamic contrasts when an EDM reference curve suggests extra brightness or compression.
Check the decoded lossy export separately for peak overshoot, clicks, silence and timing.
Deliver the requested formats with a clear version name and report any unverified listening or playback conditions.
