"""Render an editable 32-bar psybient sketch without samples or network access"""
import argparse
from pathlib import Path
import numpy as np
import soundfile as sf
from finish import band, process

RATE = 48000
CHORDS = [(38, 53, 57, 62), (34, 53, 58, 62), (29, 53, 57, 60), (33, 52, 57, 60)]


def render(folder, bpm):
    beat = 60 / bpm
    frames = round(RATE * (128 * beat + 6))
    rng = np.random.default_rng(42)
    drums, pads, bass, motif = [np.zeros((frames, 2), "f") for _ in range(4)]

    def axis(seconds):
        return np.arange(round(seconds * RATE), dtype="f") / RATE

    def add(track, pos, mono, pan=0):
        start = round(pos * beat * RATE)
        n = min(len(mono), frames - start)
        track[start:start+n] += mono[:n, None] * np.sqrt([1-pan, 1+pan])

    def phase(t, midi):
        return 2 * np.pi * 440 * 2 ** ((midi - 69) / 12) * t

    for bar in range(32):
        pos = bar * 4
        root, *tones = CHORDS[(bar // 2) % 4]
        if bar % 2 == 0:
            t = axis(8 * beat + 4)
            env = (1 - np.exp(-t / .85)) * np.exp(-np.maximum(0, t - 7.7 * beat) / .86)
            for pitch in [root + 12] + tones:
                for side in (-1, 1):
                    p = phase(t, pitch) * (1 + side * .0019)
                    add(pads, pos, .033 * env * np.sin(p + .29 * np.sin(2*p)), side * .68)
        if 4 <= bar < 28:
            for offset in ([0, 2] if bar < 12 or bar >= 24 else [0, 1, 2, 3]):
                t = axis(.49)
                p = 2*np.pi*(44*t + 1.8*(1-np.exp(-t/.014)))
                add(drums, pos+offset, .49*np.sin(p)*np.exp(-(t/.135)**1.8))
            t = axis(4 * beat)
            p = phase(t, root)
            env = np.sin(np.pi*t/(4*beat))**.45
            duck = 1 - .72*np.exp(-((t % beat)/.13)**2)
            add(bass, pos, .16*env*duck*np.tanh(1.5*np.sin(p)))
        if 6 <= bar < 26:
            t = axis(.35)
            snap = band(rng.normal(size=len(t)), RATE, (900, 6900), "bandpass")
            add(drums, pos+2, .15*(np.sin(2*np.pi*182*t)+snap)*np.exp(-t/.055))
        if 8 <= bar < 24:
            offsets = [i+.5 for i in range(4)]
            if bar % 4 == 3:
                offsets = offsets[:-1] + [3+i/6 for i in range(6)]
            for j, offset in enumerate(offsets):
                t = axis(.11)
                hat = band(rng.normal(size=len(t)), RATE, 4500, "highpass")
                add(drums, pos+offset, .071*hat*np.exp(-t/.024), .28*(-1)**j)
        if 10 <= bar < 27:
            line = [(.25, 0), (1, 2), (1.75, 1), (3.25, 0)]
            if bar % 2:
                line = [(0, 2), (.75, 1), (2.5, 0)]
            for j, (off, k) in enumerate(line):
                t = axis(1.9)
                p = phase(t, tones[k] + (12 if 20 <= bar < 24 and j == 1 else 0))
                y = np.sin(p + 1.3*np.sin(2*p)*np.exp(-t/.09))
                add(motif, pos+off, .13*y*(1-np.exp(-t/.007))*np.exp(-t/.24), .33*(-1)**j)

    for i in range(1, 5):
        d = round(.75 * beat * RATE * i)
        motif[d:] += motif[:-d, ::-1].copy() * (.34**i)
    bars = np.arange(frames, dtype="f") / (RATE*beat*4)
    wet = np.interp(bars, [0, 5, 10, 23, 28, 32], [.85, .72, .46, .45, .81, .9])[:, None]
    fade = np.clip((frames - 1 - np.arange(frames)) / (4*RATE), 0, 1)[:, None]
    buses = dict(drums=process(drums, RATE, "drums", .18),
                 pads=process(pads, RATE, "pads", wet), bass=bass, motif=motif)
    mix = sum(buses.values())
    gain = min(1, .84 / np.max(np.abs(mix)))
    folder.mkdir(parents=True, exist_ok=False)
    for name, audio in dict(buses, sketch=mix).items():
        sf.write(folder / (name + ".wav"), audio * fade * gain, RATE, subtype="PCM_24")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--bpm", type=float, default=92)
    args = parser.parse_args()
    if not 50 <= args.bpm <= 180:
        parser.error("Choose 50 to 180 BPM")
    render(args.folder, args.bpm)
