import unittest

import numpy as np

from exponencial456 import classify, clock, fit, plateau, statuses, synthetic
from extraer456 import sample
from percepcion457 import at_level, human, stats


class PruebasCurva(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(14, 301) / 30
        self.y = 50 - 7 * np.exp(-self.t / 2.5)

    def test_ajuste(self):
        f = fit(self.t, self.y)
        self.assertAlmostEqual(f["top"], 50, places=5)
        self.assertAlmostEqual(f["amplitude"], 7, places=5)
        self.assertAlmostEqual(f["tau"], 2.5, places=5)
        self.assertAlmostEqual(clock(f["tau"], 90), np.log(10) * 2.5, places=5)
        self.assertAlmostEqual(clock(f["tau"], 95), np.log(20) * 2.5, places=5)
        self.assertEqual(classify(self.t, self.y, f, 95, "meseta")[1], "admitida")

    def test_signo_y_limites(self):
        self.assertIsNone(fit(self.t, np.ones(len(self.t))))
        self.assertIsNone(fit(self.t, 1 - np.exp(-self.t / 50)))
        self.assertEqual(
            classify(self.t, -self.y, fit(self.t, -self.y), 90, "libre")[1],
            "sentido inverso",
        )
        self.assertFalse(plateau(self.t, self.t))
        self.assertTrue(plateau(self.t, self.t * 0 + 12))
        self.assertIsNone(classify(self.t, self.y, fit(self.t, self.y), 99, "libre")[0])
        for p in (0, 100, -1):
            with self.assertRaises(ValueError):
                clock(2, p)
        with self.assertRaises(ValueError):
            fit(self.t[::-1], self.y)
        with self.assertRaises(ValueError):
            fit(self.t, self.y * np.nan)

    def test_ambiguo(self):
        x, y = synthetic()
        self.assertEqual(x["fit"], y["fit"])
        self.assertNotEqual(x["knownRest"], y["knownRest"])
        self.assertEqual(x["true90"], 6)
        self.assertIsNone(y["true90"])
        self.assertAlmostEqual(x["fit"]["tau"], y["fit"]["tau"], places=5)

    def test_lectura_rgb(self):
        f = np.zeros((320, 180, 3), np.uint8)
        f[:, :, 0], f[:, :, 1], f[:, :, 2] = 10, 20, 30
        rgb = sample([f, f], np.array([0.5, 1.0]), np.tile([23.0, 39.0], (39, 1)), 0)
        np.testing.assert_allclose(rgb, [[30, 20, 10], [30, 20, 10]])
        with self.assertRaises(ValueError):
            sample([f], np.array([1.0]), np.full((39, 2), -10.0), 0)


class PruebasCortes(unittest.TestCase):
    def test_cruces(self):
        y = np.arange(301) / 300
        self.assertEqual(at_level(y, 90), 9.0)
        self.assertEqual(at_level(y.clip(0, 0.89), 88.5), 266 / 30)
        self.assertIsNone(at_level(y.clip(0, 0.89), 90))
        self.assertIsNone(at_level(None, 90))
        self.assertEqual(stats([0.5, -0.5, 0.49])["hits"], 1)
        self.assertEqual(statuses([0.5, -0.5, 0.49, None])["n"], 3)
        with self.assertRaises(ValueError):
            at_level(y[::-1], 90)

    def test_censura(self):
        y = np.arange(301) / 300
        trials = [
            ({"T": 9, "curve": y}, 9.0),
            ({"T": 9, "curve": y.clip(0, 0.91)}, 9.0),
            ({"T": 9, "curve": y}, None),
            ({"T": None, "curve": y.clip(0, 0.89)}, 8.0),
        ]
        z = human(trials, 95)
        self.assertEqual((z["eligible"], z["censored"], z["common"]["n"]), (2, 1, 1))
        self.assertAlmostEqual(z["conditionalLowerMAE"], 0.75)
        self.assertEqual(human(trials, 88.5)["partialReached"], 1)
        self.assertEqual(human(trials, 90)["partialReached"], 0)


if __name__ == "__main__":
    unittest.main()
