from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import wave

import numpy as np

from scripts import cinematic_audio


def read(path):
    with wave.open(str(path)) as handle:
        return np.frombuffer(handle.readframes(handle.getnframes()), dtype="<i2").astype(np.float32) / 32767


class CinematicAudioTests(unittest.TestCase):
    def test_score_and_effects_fit_the_reel_and_mark_the_cuts(self):
        with TemporaryDirectory() as tmp:
            score = read(cinematic_audio.music(12, Path(tmp) / "m.wav", "tarih"))
            effects = read(cinematic_audio.sfx(12, Path(tmp) / "s.wav", [5.0, 9.0], "bakim"))
            self.assertEqual(len(score), 12 * cinematic_audio.RATE)
            self.assertGreater(np.abs(score).max(), .5)
            rate = cinematic_audio.RATE
            near_cut = np.abs(effects[int(4.6 * rate):int(5.1 * rate)]).max()
            quiet = np.abs(effects[int(2.0 * rate):int(2.5 * rate)]).max()
            self.assertGreater(near_cut, quiet * 2)


if __name__ == "__main__":
    unittest.main()
