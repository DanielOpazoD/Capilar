import unittest

import numpy as np

from banco576 import family
from decision579 import combine
from lector580 import analyze, read
from observacion576 import WORK, features


class Modelo(unittest.TestCase):
    def test_ingreso(self):
        for bad in ({}, {"frames": []}, None, []):
            self.assertIsNone(analyze(bad, 2222000)["candidatoExperimentalT90"])
        self.assertIsNone(read(np.full((81, 60), np.nan))["candidatoExperimentalT90"])

    def test_perdida_tardia(self):
        _, _, _, z, q, g = next(family(5760516))
        self.assertTrue(np.isfinite(g).all())
        original = features(z, q, g)
        self.assertTrue(np.isfinite(original).all())
        for j in (0, 1, 2):
            a = [t.copy() for t in (z, q, g)]
            a[j][102] = np.nan
            damaged = features(*a)
            np.testing.assert_array_equal(original[:81], damaged[:81])
            self.assertTrue(np.isnan(damaged[81:]).all())

    def test_abstencion(self):
        s = {"time": np.array([3.7, np.nan, np.nan])}
        t = {"time": np.array([4.1, 7.6, 7.4])}
        times, spent = combine(s, t, np.array([True, True, False]))
        np.testing.assert_array_equal(times, [3.7, 7.6, np.nan])
        np.testing.assert_array_equal(spent, [8, 10, 0])

    @unittest.skipUnless(
        (WORK / "calibra_decisiones.npz").exists(), "Requiere la calibración local"
    )
    def test_coherencia_con_lotes(self):
        with np.load(WORK / "calibra_x.npz") as f:
            x = f["x"]
            z = f["largo"]
        with np.load(WORK / "calibra_decisiones.npz") as d:
            for sec in (8, 10, 0):
                for k in np.flatnonzero(d["confirmacion"] == sec)[:3]:
                    value = read(x[k], z[k])
                    self.assertEqual(value["confirmadoAlSegundo"], sec or None)
                    if sec:
                        self.assertAlmostEqual(
                            value["candidatoExperimentalT90"],
                            d["c580"][k],
                            delta=0.0002,
                        )
                    partial = read(x[k])
                    if sec == 8:
                        self.assertEqual(partial, value)
                    else:
                        self.assertIsNone(partial["candidatoExperimentalT90"])
                    damaged = z[k].copy()
                    damaged[0, 0] += 1
                    self.assertEqual(
                        read(x[k], damaged)["candidatoExperimentalT90"],
                        partial["candidatoExperimentalT90"],
                    )


if __name__ == "__main__":
    unittest.main()
