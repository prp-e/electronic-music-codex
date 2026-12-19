"""Exercise the renderer and DSP invariants in a temporary directory"""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import soundfile as sf
from finish import process
from sketch import render, RATE


def check():
    silent = np.zeros((RATE, 2), "f")
    for mode in ("pads", "drums"):
        assert not process(silent, RATE, mode, .5).any(), mode
    impulse = np.zeros((3 * RATE, 2), "f")
    impulse[0] = 1
    assert np.std(process(impulse, RATE, "pads", .6)[RATE:]) > 1e-7
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / "render"
        render(folder, 120)
        total = np.zeros((70 * RATE, 2))
        for name in ("pads", "bass", "drums", "motif", "sketch"):
            audio, rate = sf.read(folder / (name + ".wav"))
            assert rate == RATE and audio.shape == total.shape
            assert np.isfinite(audio).all() and .001 < np.max(abs(audio)) < 1
            if name == "drums":
                assert np.max(abs(audio[:8*RATE])) < 2e-7
                assert np.max(abs(audio[58*RATE:])) < 2e-7
            if name == "sketch":
                assert np.max(abs(total - audio)) < 1e-6
            else:
                total += audio
    print("Audio checks passed")


if __name__ == "__main__":
    check()
