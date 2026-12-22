"""Pruebas de la reconstrucción, la política y el lector completo."""

import unittest

import numpy as np

from espacio288 import MASK, corrected, maps
from persistencia290 import evidence
from regla291 import calibrate, choose, intervals
from sello292 import verify


def constant():
    x = np.full((1, 39, 150, 4), 0.8, dtype="f")
    x[..., :3] = [180.0, 120.0, 80.0]
    return x


def synthetic(n):
    checks = np.tile([6.95, 7.05, 0.08, 4.0, 3.0, 3.0, 0.0], (n, 1))
    ev = {
        "drift": np.zeros(n),
        "votes": np.zeros(n),
        "agree": np.zeros(n),
        "falange_checks": checks.copy(),
        "halo_checks": checks.copy(),
    }
    old = np.zeros(n, bool)
    t = np.full(n, 7.0)
    tests = {str(i): np.ones(n, bool) for i in range(10)}
    tests["respaldo regional insuficiente"] = np.zeros(n, bool)
    retro = np.full((n, 28), 2.0)
    return old.copy(), t, tests, retro, old, ev


class Optical(unittest.TestCase):
    def test_weights(self):
        np.testing.assert_allclose(MASK.sum(1), 1, atol=1.0e-6)
        self.assertFalse((MASK[:6, 127:] != 0).any())
        self.assertFalse((MASK[6:, :127] != 0).any())
        self.assertTrue((np.count_nonzero(MASK[6:], axis=0) <= 1).all())

    def test_reference(self):
        x = constant()
        x[:, 1:, :, 0] *= 1.04
        x[:, 1:, :, 1] *= 0.96
        for k in ("falange", "halo"):
            np.testing.assert_allclose(corrected(maps(x), k)[2], 0, atol=1.0e-5)
        x[:, 1:, 127:135, 1] *= 0.95
        np.testing.assert_allclose(corrected(maps(x), "falange")[2], 0, atol=1.0e-5)
        self.assertTrue((corrected(maps(x), "halo")[2] > 0.04).all())

    def test_saturation(self):
        x = constant()
        x[:, 1:, :, 0] = 255
        self.assertFalse(corrected(maps(x), "falange")[1].any())
        ev = evidence(x)
        self.assertEqual(ev["falange_checks"][0, 3], 0)

    def test_drift(self):
        x = constant()
        x[:, 1:, :, 0] *= 1 + np.linspace(0, 0.04, 38)[:, None]
        x[:, 1:, :, 1] *= 1 - np.linspace(0, 0.04, 38)[:, None]
        ev = evidence(x)
        self.assertEqual(ev["votes"][0], 4)
        self.assertGreater(ev["drift"][0], 0.04)
        x[:, 1:, 127:, :3] = [180.0, 120.0, 80.0]
        self.assertEqual(evidence(x)["votes"][0], 0)

    def test_incomplete(self):
        x = constant()
        with self.assertRaises(ValueError):
            maps(x[:, :38])
        x[:, 20, :, 1] = np.nan
        with self.assertRaises(ValueError):
            maps(x)


class Policy(unittest.TestCase):
    def test_rejections(self):
        args = synthetic(13)
        ok, _t, tests, r, old, ev = args
        checks = ev["halo_checks"]
        checks[1, 2] = 0.10
        checks[2, 3] = 2
        checks[3, 4] = 1
        checks[4, 5] = 1
        checks[5, 6] = 0.03
        checks[6, :2] = 7.61
        checks[7, :2] = 10.0
        checks[8, 0] = 5.5
        r[9, 19] = 1
        tests["0"][10] = False
        ok[11:] = old[11:] = True
        ev["votes"][12] = 2
        ev["agree"][12] = 3
        ev["drift"][12] = 0.05
        keep, why, _ = choose(*args)
        self.assertEqual(np.flatnonzero(keep).tolist(), [0, 11])
        self.assertEqual(why[[0, 11, 12]].tolist(), ["adicional", "previa", "deriva"])
        ev["drift"][0] = np.nan
        with self.assertRaises(ValueError):
            choose(*args)

    def test_bound(self):
        args = synthetic(1)
        for name in ("falange", "halo"):
            args[-1][name + "_checks"][0, :2] = 7.75
        self.assertFalse(choose(*args)[0][0])

    def test_hands(self):
        hands = np.repeat(np.arange(40), 4)
        truth = np.zeros(len(hands))
        t = np.arange(len(hands)) * 0.01
        data = calibrate(t, truth, np.ones_like(t), hands, t >= 0)
        self.assertEqual(data["rank"], 39)
        self.assertAlmostEqual(data["multiplier"], 1.55)
        with self.assertRaises(ValueError):
            calibrate(t, truth, np.ones_like(t), hands, hands < 5)
        lo, hi = intervals(
            np.array([7.0]),
            np.zeros((1, 28)),
            np.array([[6.7, 7.2]]),
            np.array(["adicional"]),
            {"late": data, "other": data},
        )
        self.assertEqual((lo[0], hi[0]), (6.7, 7.2))

    def test_seal(self):
        verify()

    def test_isolation(self):
        from reticula264 import raw

        x = raw("validation")[:8]
        a = evidence(x)
        i = [4, 2, 6, 2]
        b = evidence(x[i])
        for key, v in a.items():
            np.testing.assert_allclose(v[i], b[key], atol=1.0e-6)


if __name__ == "__main__":
    unittest.main()
