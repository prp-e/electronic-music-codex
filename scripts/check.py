"""Exercise the renderer and DSP invariants in a temporary directory"""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import soundfile as sf
from finish import process
from sketch import drum_grid, render, RATE


def check():
    events = list(drum_grid())
    assert len(events) == 96 + 20 + 64
    for voice, start, stop, step in (("kick", 16, 112, 1),
                                     ("snare", 26, 104, 4),
                                     ("hat", 32.5, 96, 1)):
        positions = [pos for pos, name in events if name == voice]
        assert positions == list(np.arange(start, stop, step)), voice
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
                for pos, voice in events:
                    if voice == "snare":
                        continue
                    start = round(pos * RATE / 2)
                    assert np.max(abs(audio[start:start+RATE//200])) > .002, (pos, voice)
                assert np.max(abs(audio[:8*RATE])) < 2e-7
                assert np.max(abs(audio[58*RATE:])) < 2e-7
            if name == "sketch":
                assert np.max(abs(total - audio)) < 1e-6
            else:
                total += audio
    print("Audio checks passed")


if __name__ == "__main__":
    check()
