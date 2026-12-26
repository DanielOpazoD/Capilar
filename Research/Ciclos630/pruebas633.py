"""Pruebas portátiles de la decisión sin datos de los exámenes."""

import unittest
from unittest.mock import patch

import numpy as np

import decision633 as d
from fusion632 import FIELDS, features
from pruebas_selector630 import sample


def prepared(indices=slice(None)):
    a, f = sample(indices)
    g = {k: np.zeros_like(f["t"]) for k in FIELDS}
    g.update(t=f["t"], ok=f["ok"].copy(), worst=np.full_like(f["t"], 4.0))
    return a, f, g


class Fusion(unittest.TestCase):
    def test_tiempo_y_columnas(self):
        a, f, g = prepared()
        x, _ = features(a, f, g)
        np.testing.assert_allclose(x[:, 54], d.estimate(a, f)[0])
        np.testing.assert_allclose(x[:, 67], g["t"])
        np.testing.assert_allclose(x[:, 66], x[:, 54] + x[:, 65])
        with self.assertRaises(ValueError):
            features(a, f, dict(g, t=g["t"][:-1]))

    def test_sin_etiquetas(self):
        args = prepared()
        m = d.candidates(*args)
        self.assertEqual(tuple(m), d.MODES)
        for k, t in m.items():
            ix = [0, 1, 1, 3]
            subset = [dict(row, verdad=np.array([99] * 4)) for row in prepared(ix)]
            np.testing.assert_allclose(d.read(*subset, k), t[ix], atol=1e-9)
            self.assertTrue(np.all(np.isnan(t) | ((t > 0) & (t <= 8))))
        np.testing.assert_array_equal(np.isnan(m["629"]), np.isnan(m["632T"]))

    def test_correccion_y_datos_incompletos(self):
        a, f, g = prepared()
        for k in ("ok", "last", "camera"):
            invalid = {**g, k: np.full_like(g[k], False if k == "ok" else np.nan)}
            self.assertTrue(np.isnan(d.read(a, f, invalid, "633B")).all())
        m = d.candidates(a, f, g)
        common = np.isfinite(m["629"]) & np.isfinite(m["633R"])
        self.assertTrue(common.any())
        self.assertTrue((abs(m["629"][common] - m["633R"][common]) <= 0.025001).all())
        with self.assertRaises(ValueError):
            d.read(a, f, g, "otro")

    def test_confirmacion(self):
        a, f, g = prepared([1])
        with patch.object(
            d,
            "compute",
            return_value=(g["t"], np.array([5.0]), np.array([4.0]), np.array([True])),
        ):
            self.assertTrue(np.isnan(d.read(a, f, g, "629")[0]))
            self.assertTrue(np.isfinite(d.read(a, f, g, "633B")[0]))
            for param in ("maxRest", "maxDef"):
                g[param][0] = 0.10
                self.assertTrue(np.isnan(d.read(a, f, g, "633B")[0]))
                g[param][0] = 0.0
            g["t"][0] = 8.01
            self.assertTrue(np.isnan(d.read(a, f, g, "633B")[0]))


if __name__ == "__main__":
    unittest.main()
