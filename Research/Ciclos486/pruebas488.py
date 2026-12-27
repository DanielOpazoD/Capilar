"""Controles sintéticos para la corrección local de luz de 488."""

import json
import unittest

import cv2 as cv
import numpy as np

import luz488 as model


def scene(press=True, dim=True, motion=True, neighbor=True, stop=False):
    y, x = np.mgrid[:256, :144]
    inside = (abs(x - 44) < 22) & (y > 34)
    other = (abs(x - 102) < 21) & (y > 28)
    rgb = np.full((256, 144, 3), 23.0, dtype=float)
    rgb[inside | other] = [84.0, 108.0, 168.0]
    weight = np.exp(-((x - 44) ** 2 + (y - 74) ** 2) / 260)
    frames = []
    centers = []
    for t in model.TIMES:
        deficit = 1 / (1 + 9 * (t / 6.4) ** 2.4)
        current = rgb.copy()
        if neighbor:
            current[other, 1] += 40 * np.exp(-t / 4)
        if press:
            if stop:
                deficit = max(0.16, deficit)
            current[inside] += (
                weight[inside, None] * np.array([17.0, 23.0, 2.0]) * deficit
            )
        if dim:
            current *= np.exp(-np.array([0.075, 0.063, 0.012]) * (1 - np.exp(-t / 2.5)))
        move = (
            np.rint([3 * np.sin(t), 2 * np.cos(t)]).astype(int)
            if motion
            else np.zeros(2, int)
        )
        frames.append(np.roll(current, move[::-1], axis=(0, 1)))
        centers.append(np.array([44.0, 74.0]) + move)
    return dict(
        rest=rgb.astype("u1"),
        frames=np.rint(frames).astype("u1"),
        valid=np.ones(19, bool),
        anchor=np.array([44.0, 74.0]),
        centers=np.stack(centers),
        times=model.TIMES.copy(),
        affine=np.tile(np.eye(2), (19, 1, 1)),
    )


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv.setNumThreads(1)

    def test_invalid(self):
        bad = scene()
        bad["centers"][7, 0] = np.nan
        for s in [None, {}, bad, dict(bad, frames=[]), dict(bad, times=np.arange(19))]:
            p = model.predict(s)
            self.assertIsNone(p["time"])
            self.assertIsNone(p["forecast"])
            json.dumps(p, allow_nan=False)

    def test_local_light(self):
        a = model.predict(scene(dim=False))
        b = model.predict(scene(dim=True))
        self.assertGreater(abs(b["drift"][-1]), 4)
        self.assertLess(np.mean(abs(np.array(a["curve"]) - b["curve"])), 0.035)
        self.assertLess(
            np.mean(abs(np.array(a["curve"]) - b["curve"])),
            np.mean(abs(np.array(a["curve"]) - b["prior"])),
        )
        json.dumps(b, allow_nan=False)

    def test_motion(self):
        a = model.predict(scene(motion=False))
        b = model.predict(scene())
        self.assertEqual(a, b)

    def test_neighbor(self):
        a = model.predict(scene(neighbor=False))
        b = model.predict(scene(neighbor=True))
        self.assertEqual(a, b)
        self.assertIsNone(model.predict(scene(press=False))["forecast"])

    def test_late_unsupported(self):
        s = scene()
        s["valid"][-1] = False
        self.assertIsNone(model.predict(s)["time"])

    def test_missing_start(self):
        s = scene()
        s["valid"][0] = False
        p = model.predict(s)
        self.assertEqual(p["first"], 1)
        self.assertIsNone(p["curve"][0])
        self.assertIsNone(p["time"])

    def test_stopped(self):
        self.assertIsNone(model.predict(scene(stop=True))["time"])

    def test_no_shaft(self):
        s = scene()
        s["rest"][100:] = 27
        self.assertIsNone(model.predict(s)["time"])

    def test_observed_threshold(self):
        s = scene()
        p = model.predict(s)
        self.assertIsNotNone(p["forecast"])
        self.assertLess(abs(p["forecast"] - 6.4), 0.6)
        if p["time"] is not None:
            self.assertTrue(p["agrees"])
            self.assertIsNotNone(p["crossing"])
            self.assertGreater(p["score"], 0)


if __name__ == "__main__":
    unittest.main()
