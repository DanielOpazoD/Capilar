"""Pruebas de la estimación espacial independientes de los tiempos de referencia."""

import json
import unittest
import cv2 as cv
import numpy as np

from pruebas463 import fixture
from superficie468 import OFF, connected, estimate, mesh, norm


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv.setNumThreads(1)

    def test_isolated(self):
        central = norm(OFF) < 8
        contrast = np.where(central, 10.0, 0.0)
        contrast[3] = 50.0
        np.testing.assert_array_equal(connected(contrast, norm(OFF) <= 18), central)

    def test_translation(self):
        s = fixture(shift=True)
        noise = np.random.default_rng(468).integers(
            0, 32, size=s["rest"].shape[:2], dtype=np.uint8
        )
        s["rest"][..., 2] += noise
        for frame, center in zip(s["frames"], s["centers"], strict=True):
            frame[..., 2] += np.roll(
                noise, (center - s["anchor"]).astype(int)[::-1], (0, 1)
            )
        ref, current, support, area = mesh(s, np.eye(2))
        np.testing.assert_allclose(ref, s["anchor"] + OFF)
        np.testing.assert_allclose(current, s["centers"][:, None, :] + OFF, atol=0.1)
        self.assertGreater(support.mean(), 0.5)
        np.testing.assert_allclose(area, 1.0, atol=0.05)

    def test_fixed_weights(self):
        s = fixture()
        a = estimate(s)
        self.assertGreater(len(a["zones"]), 8)
        self.assertAlmostEqual(sum(z["weight"] for z in a["zones"]), 1.0)
        self.assertEqual(len(a["zones"]) * 25, a["area"])
        np.testing.assert_allclose(a["centroid"], s["anchor"], atol=0.1)
        s["valid"][1:] = False
        b = estimate(s)
        for first, lost in zip(a["zones"], b["zones"], strict=True):
            self.assertEqual(first["id"], lost["id"])
            self.assertEqual(first["weight"], lost["weight"])
            self.assertEqual(lost["curve"], [1.0] + [None] * 18)
        json.dumps(b, allow_nan=False)

    def test_lighting(self):
        a = estimate(fixture(lighting=0.085))
        center = next(z for z in a["zones"] if z["id"] == 24)
        self.assertGreater(center["raw"][-1], 0.4)
        self.assertLess(abs(center["curve"][-1]), 0.06)
        self.assertGreater(a["score"], 0.8)

    def test_no_support(self):
        self.assertFalse(estimate(None)["zones"])
        self.assertFalse(estimate(fixture(amplitude=0.0, lighting=0.085))["zones"])
        s = fixture()
        s["valid"][0] = False
        self.assertFalse(estimate(s)["zones"])
        s = fixture()
        s["frames"][0, :, :, :] = 255
        self.assertFalse(estimate(s)["zones"])

    def test_pause(self):
        a = estimate(fixture(pause=True))
        center = next(z for z in a["zones"] if z["id"] == 24)
        self.assertGreater(center["curve"][-1], 0.1)


if __name__ == "__main__":
    unittest.main()
