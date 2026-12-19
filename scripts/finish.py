"""Stereo drum and pad processing for aligned, isolated stems"""
import argparse
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal


def band(x, rate, hz, kind="lowpass"):
    sos = signal.butter(2, hz, kind, fs=rate, output="sos")
    return signal.sosfilt(sos.astype("f"), x, axis=0)


def diffuse(x, rate, seconds, delay, seed):
    # Generate an impulse response only, never add noise directly to the audio
    t = np.arange(round(rate * (seconds + delay)), dtype="f") / rate
    t = np.maximum(t - delay, 0)
    envelope = (1 - np.exp(-t / min(.16, seconds / 32))) * np.exp(-6.908 * t / seconds)
    ir = np.random.default_rng(seed).standard_normal((len(t), 2), dtype="f")
    ir *= envelope[:, None]
    ir /= np.linalg.norm(ir, axis=0)
    wet = signal.oaconvolve(x, ir, axes=0)[:len(x)]
    wet[:round(rate * delay)] = 0
    return wet


def process(x, rate, role, wet):
    if role == "drums":
        rounded = band(np.tanh(3.3 * x) / 3.3, rate, 5850)
        dry = .17 * x + .83 * rounded + .26 * band(x - rounded, rate, 135)
        tail = diffuse(band(dry, rate, (360, 4800), "bandpass"), rate, .55, .013, 102)
        return dry + wet * tail
    low = band(x, rate, (170, 1550), "bandpass")
    high = band(x, rate, (1550, 4600), "bandpass")
    tail = diffuse(low, rate, 10.8, .048, 998)
    tail += diffuse(high, rate, 6.3, .048, 999)
    tail *= min(3, np.std(x) / max(np.std(tail), 1e-8))
    return .81 * x + wet * tail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["drums", "pads"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--wet", type=float, help="Return gain from 0 to 1")
    parser.add_argument("--tail", type=float, default=0, help="Extra seconds after the source")
    args = parser.parse_args()
    wet = args.wet if args.wet is not None else (.18 if args.role == "drums" else .62)
    if not (0 <= wet <= 1 and 0 <= args.tail <= 15):
        parser.error("Expected wet 0..1 and tail 0..15")
    x, rate = sf.read(args.source, dtype="float32", always_2d=True)
    if rate < 22050 or x.shape[1] > 2 or not x.size or not np.isfinite(x).all():
        parser.error("Expected finite mono or stereo audio at 22050 Hz or above")
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    if args.tail:
        x = np.pad(x, ((0, round(rate * args.tail)), (0, 0)))
    y = process(x, rate, args.role, wet)
    with sf.SoundFile(args.output, "x", rate, 2, subtype="FLOAT", format="WAV") as dest:
        dest.write(y)
    print(f"{len(y)/rate:.3f}s stereo float WAV, sample peak {np.max(np.abs(y)):.4f}")


if __name__ == "__main__":
    main()
