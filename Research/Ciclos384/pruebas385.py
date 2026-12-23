"""Controles portátiles de color, identidad y particiones del ciclo 385."""

import json
import unittest

import numpy as np

from evaluar385 import HERE, SEEDS, summarize
from restaurar385 import channels, fit, predict


class Contraste(unittest.TestCase):
    def test_static(self):
        # Cualquier ajuste debe dar cambio cero con un parche fijo.
        x = np.random.default_rng(385).uniform(0, 255, (17, 17, 3))
        v = np.repeat(x[None], 39, axis=0)
        np.testing.assert_allclose(predict(v, {"coef": [123.0] * 13}), 0, atol=1e-12)

    def test_green(self):
        x = np.full((39, 17, 17, 3), 95.0)
        x[-1, :, :, 1] = 105.0
        v, _ = channels(x)
        np.testing.assert_allclose(v[:-1], 0, atol=1e-12)
        self.assertAlmostEqual(v[-1], 74 * np.log(105.5 / 95.5), places=8)

    def test_invalid(self):
        x = np.zeros((39, 17, 17, 3))
        with self.assertRaises(ValueError):
            channels(x[:38])
        x[3, 0, 0, 1] = np.nan
        with self.assertRaises(ValueError):
            channels(x)

    def test_symmetry(self):
        # La inversión de las ramas de todos los pares conserva el ajuste.
        rng = np.random.default_rng(390)
        x = rng.standard_normal((8, 2, 38, 13))
        z = rng.standard_normal((8, 2, 38))
        p = fit(x, z)
        q = fit(x[:, ::-1], z[:, ::-1])
        np.testing.assert_allclose(p["coef"], q["coef"], atol=1e-12)
        self.assertTrue(np.isfinite(p["coef"]).all())


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads((HERE / "Restauracion385.json").read_text())

    def test_groups(self):
        self.assertEqual(sorted(r["seed"] for r in self.d["rows"]), sorted(SEEDS))
        self.assertEqual(len(self.d["models"]), 8)
        for fold in range(4):
            rows = [r for r in self.d["rows"] if r["fold"] == fold]
            self.assertEqual(len(rows), 10)
            self.assertEqual(sum(r["target"] >= 8 for r in rows), 5)
            self.assertTrue(all(r["limit"] < 0.90 for r in rows))

    def test_identity(self):
        matched = 0
        for r in self.d["rows"]:
            self.assertNotEqual(*r["hashes"]["encoded"][0])
            self.assertTrue(r["changed"]["rgb"] > 0)
            for i, k in enumerate(("crf17", "crf28"), 1):
                if len(set(r["hashes"]["encoded"][i])) == 1:
                    self.assertEqual(*r["hashes"]["decoded"][i])
                if len(set(r["hashes"]["decoded"][i])) == 1:
                    matched += 1
                    self.assertEqual(r["changed"][k], 0)
                    self.assertEqual(r[k]["direct"]["gap"], 0)
                    self.assertEqual(r[k]["adjusted"]["gap"], 0)
        self.assertGreaterEqual(matched, 1)

    def test_tables(self):
        self.assertEqual(summarize(self.d), self.d["summary"])


if __name__ == "__main__":
    unittest.main()
