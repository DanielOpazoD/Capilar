"""Controles fotométricos sintéticos de la referencia múltiple."""

import json
import unittest
import cv2 as cv
import numpy as np
from reposo463 import estimate, first


def fixture(amplitude=0.17, lighting=0.0, pause=False, shift=False):
    y, x = np.mgrid[:256, :144]
    anchor = np.array([72, 68])
    hand = (abs(x - 72) < 23) & (y >= 40)
    rest = np.where(hand[..., None], [88.0, 118.0, 170.0], [32.0, 32.0, 32.0])
    target = (x - 72) ** 2 + (y - 68) ** 2 < 13**2
    times = np.arange(0.5, 10, 0.5)
    frames = []
    centers = []
    for j, t in enumerate(times):
        residual = 10 ** (-(t - 0.5) / 5)
        if pause:
            residual = max(0.15, residual)
        step = lighting * (t - 0.5) / 9 + amplitude * residual * target
        frame = rest.copy()
        frame[:, :, :2] *= np.exp(step[..., None])
        move = np.array([j % 7, j % 4]) if shift else np.zeros(2, int)
        frames.append(np.roll(frame, move[::-1], (0, 1)))
        centers.append(anchor + move)
    return dict(
        rest=rest.astype("u1"),
        frames=np.rint(frames).astype("u1"),
        anchor=anchor.astype(float),
        centers=np.array(centers),
        valid=np.ones(19, bool),
        times=times,
        affine=np.tile(np.eye(2), (19, 1, 1)),
    )


class Tests(unittest.TestCase):
    def test_lighting(self):
        r = estimate(fixture(lighting=0.085))
        self.assertEqual(r["witnesses"], 4)
        self.assertGreater(r["score"], 0.95)
        self.assertLess(abs(r["end"]), 0.06)
        self.assertGreater(r["rawEnd"], 0.4)
        self.assertAlmostEqual(r["time"], 5.5, delta=0.6)
        self.assertLessEqual(r["endLow"], r["end"])
        self.assertGreaterEqual(r["endHigh"], r["end"])

    def test_motion(self):
        a = estimate(fixture())
        b = estimate(fixture(shift=True))
        self.assertEqual(a, b)
        self.assertIsNotNone(a["time"])

    def test_no_whitening(self):
        r = estimate(fixture(amplitude=0, lighting=0.08))
        self.assertIsNone(r["score"])
        self.assertIsNone(r["time"])

    def test_pause(self):
        r = estimate(fixture(pause=True))
        self.assertGreater(r["end"], 0.10)
        self.assertIsNone(r["time"])

    def test_dark(self):
        s = fixture()
        s["rest"][:] = 0
        self.assertIsNone(estimate(s)["score"])

    def test_partial(self):
        for missing in ([0], [-3, -2], range(2, 16)):
            s = fixture()
            s["valid"][list(missing)] = False
            self.assertIsNone(estimate(s)["time"])
        s = fixture()
        s["valid"][8] = False
        a = estimate(s)
        self.assertIsNone(a["curve"][8])
        self.assertEqual(len(a["curve"]), 19)

    def test_invalid(self):
        for field in ["times", "affine", "anchor"]:
            s = fixture()
            s[field].flat[0] = np.nan
            self.assertIsNone(estimate(s)["end"])
        self.assertIsNone(estimate(None)["time"])
        json.dumps(estimate(None), allow_nan=False)

    def test_no_single_frame(self):
        t = np.arange(4)
        self.assertIsNone(first(t, np.array([1, 0.05, 0.11, 0.04])))
        self.assertIsNone(first(t * 2, np.array([1, 0.11, 0.07, 0.04])))


if __name__ == "__main__":
    cv.setNumThreads(1)
    unittest.main()
