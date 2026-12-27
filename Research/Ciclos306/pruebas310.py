"""Pruebas independientes de etiquetas de examen."""

import unittest
from unittest.mock import patch

import numpy as np
import torch

from lector310 import batch, show
from mecanica307 import shift
from regla309 import choose, intervals
from residuo307 import adjust
from senales308 import model, read
from train306 import loss, paired, warp
from trayectoria306 import decompose


class Tests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        self.rng = np.random.default_rng(310)
        self.x = self.rng.normal(0, 0.16, (3, 38, 92)).astype("f")
        self.raw = self.rng.uniform(20, 210, (3, 39, 150, 4)).astype("f")
        self.raw[:, :, :, 3] = 0.5

    def test_shift(self):
        p = {"cameraStart": 0.1, "motionPeriod": 2.1, "motionPhase": 0.9, "drift": 4.7}
        x, y = shift((192, 108), 1.1, p, "entera")
        for v in [x, y]:
            np.testing.assert_array_equal(v, np.rint(v))
        x1, _ = shift((192, 108), 1.1, p, "fraccion")
        x2, _ = shift((192, 108), 1.1, p, "deforma")
        self.assertGreater(float(abs(x - x1).max()), 0.01)
        self.assertLessEqual(float(abs(x - x1).max()), 0.5)
        self.assertGreater(float(np.std(x2 - x1)), 0.1)
        np.testing.assert_array_equal(
            shift((10, 8), 0.01, p, "deforma"), shift((10, 8), 0.0, p, "neutra")
        )

    def test_pose(self):
        pts = self.rng.normal(30, 5, (28, 2))
        phase = np.linspace(0, 0.07, 39)
        a, b = np.cos(phase), np.sin(phase)
        rot = np.stack([a, b, -b, a], 1).reshape(39, 2, 2)
        xy = pts @ rot + np.arange(39)[:, None, None] * 0.15
        v = np.concatenate([xy, np.ones((39, 28, 1))], axis=2)
        v[5:, 2, 0] += 0.30
        d = decompose(v[:, :13], v[:, 13:])
        np.testing.assert_allclose(d["pose"], xy[:, :13], atol=1e-6)
        np.testing.assert_allclose(d["angle"], phase, atol=1e-6)
        np.testing.assert_allclose(d["local"][5:, 2, 0], 0.3, atol=1e-6)

    def test_constant(self):
        v = self.raw
        v[:, 1:] = v[:, :1]
        x, _, motion = adjust(v, self.x)
        np.testing.assert_allclose(x, self.x, atol=5.0e-6)
        self.assertLess(float(abs(motion).max()), 1.0e-5)

    def test_limits(self):
        v = self.raw.copy()
        corrected, _, motion = adjust(v, self.x)
        self.assertLess(np.linalg.norm(motion, axis=-1).max(), 0.18001)
        v[:, :, :, 1] = self.rng.uniform(25, 200, v.shape[:3])
        np.testing.assert_allclose(adjust(v, self.x)[2], motion, atol=1e-6)
        np.testing.assert_array_equal(corrected[:, :, :14], self.x[:, :, :14])

    def test_timing(self):
        x = torch.tensor(self.x)
        torch.testing.assert_close(warp(x, torch.ones(3)), x)
        y = torch.zeros(3, 52)
        with torch.no_grad():
            for i in range(8):
                m = model(i)
                out = m(x)
                self.assertTrue((out[3] > 0).all() and (out[4] > 0).all())
                y[:, 1] = 0
                original = loss(out, y, m.axis)
                y[:, 1] = 9.5
                torch.testing.assert_close(loss(out, y, m.axis), original)

    def test_consistency(self):
        x = torch.tensor(self.x[:1]).expand(8, -1, -1)
        p = torch.tensor([5.0, -5.0] * 4)
        t = torch.ones(8)
        r = torch.zeros(8, 38)
        args = (t, r, None, None, None, None)
        value = paired((p, *args), x, 1, 1)
        p[-1] = 5
        self.assertGreater(float(paired((p, *args), x, 1, 1)), float(value))

    def test_independent(self):
        a = read(self.x, self.raw)
        b = read(self.x[:1], self.raw[:1])
        for k in b:
            np.testing.assert_allclose(a[k][:1], b[k], atol=3e-5)

    def test_block(self):
        self.assertEqual(show(8.0), "≥8 s")
        self.assertEqual(show(7.25), "7,25 s")
        with self.assertRaises(ValueError):
            batch({"T": None}, self.raw)
        with self.assertRaises(ValueError):
            batch({"profile": self.x}, self.raw[:2])
        a = {"profile": self.x, "start": np.array([-1.0, 0.0, 0.0])}
        with self.assertRaises(ValueError):
            batch(a, self.raw)
        self.raw[1, 1, 1, 1] = np.nan
        with self.assertRaises(ValueError):
            batch({"profile": self.x}, self.raw)

    def test_gates(self):
        one = np.ones(9)
        zero = np.zeros(9)
        old = np.arange(9) < 3
        a = {"admitted": old, "t": one * 6.5, "width": one * 0.3}
        e = {
            "bound": one * 0.05,
            "floor": one,
            "p3": one,
            "fragility": zero.copy(),
            "wobble": zero.copy(),
            "sd": one * 0.12,
            "clock": one * 6.7,
            "upper": one * 7.2,
            "lower": one * 5.9,
        }
        w = {
            "drift": zero.astype(bool),
            "shaft": zero,
            "z": zero,
            "halo": zero,
            "turn": zero,
            "prob": one.copy(),
            "tail": zero,
            "date": one * 6.5,
        }
        r = {
            "event": one.copy(),
            "large": zero.copy(),
            "after": zero,
            "miss": zero.copy(),
            "joint": zero.copy(),
            "absolute": one * 0.25,
        }
        w["drift"][1] = True
        w["prob"][1] = 0.2
        r["miss"][2] = 0.6
        r["joint"][2] = 0.3
        e["sd"][2] = 0.3
        e["wobble"][4] = 0.18
        e["upper"][5] = 8.0
        r["event"][6] = 0.5
        w["drift"][7] = True
        r["large"][8] = 0.1
        with patch("regla309.spatial", return_value=(~old, ~old)):
            keep, date, scale, _, _ = choose(a, e, w, r)
        np.testing.assert_array_equal(np.flatnonzero(keep), [0, 3])
        np.testing.assert_allclose(date[keep], [6.5, 6.55])
        lo, hi = intervals(date, scale)
        self.assertTrue(((lo < date) & (date < hi)).all())


if __name__ == "__main__":
    unittest.main()
