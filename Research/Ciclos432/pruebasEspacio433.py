"""Pruebas portables de persistencia, picos y cálculo independiente."""

import json
import unittest

import numpy as np

from espacio433 import REGIONS, WEIGHTS, area_peak, features, normalized, predict


def fixture():
    x = np.zeros((4, 38, 124))
    for j in REGIONS:
        x[:, :, j : j + 13] = 1
        x[0, -1, j] = 0.01
        x[1, -5:, j : j + 8] = 0.08
        x[2, -4:, j : j + 13] = 0.09
        x[3, -6:, j : j + 13] = 0.08
    x[:, :, 69] = 1
    return x


class Support(unittest.TestCase):
    def test_single_peak(self):
        out = predict(fixture())
        self.assertEqual(out[0]["area"], 0)
        self.assertGreater(out[0]["peak"], out[-1]["peak"])

    def test_extent(self):
        for j in REGIONS:
            a, _ = area_peak(*normalized(fixture(), j))
            np.testing.assert_allclose(a, [0, 8 / 13, 0, 1])

    def test_lost(self):
        q = predict(np.zeros((1, 38, 124)))
        self.assertEqual(q, [{"area": 0.0, "peak": 0.0, "cross": 0.0, "lost": 1.0}])

    def test_batch(self):
        x = fixture()
        a = predict(x)
        for i in range(len(a)):
            solo = predict(x[i : i + 1])[0]
            for k, p in solo.items():
                self.assertTrue(0 <= p <= 1)
                self.assertAlmostEqual(p, a[i][k], places=10)

    def test_smallness(self):
        x = fixture()
        self.assertEqual(predict(x[:0]), [])
        with self.assertRaises(ValueError):
            predict(x[:, :32])
        x[0, 5, 0] = np.nan
        with self.assertRaises(ValueError):
            predict(x)

    def test_fields(self):
        a, p = features(fixture())
        self.assertEqual(a.shape, (4, 315))
        self.assertEqual(p.shape, (4, 36))

    def test_clock_invariance(self):
        x = fixture()
        baseline = predict(x)
        x[:, :, 23:36] = 0.7
        self.assertEqual(predict(x), baseline)

    def test_labels(self):
        labels = json.loads(WEIGHTS.with_name("Etiquetas434.json").read_text())
        self.assertEqual(len(labels), 6)
        self.assertEqual(sum(len(v) for v in labels.values()), 2304)
        self.assertEqual(
            sum(a[0] == 0 for v in labels.values() for a in v.values()), 81
        )

    def test_diagnostic(self):
        d = json.loads(WEIGHTS.with_name("Espacio433.json").read_text())
        self.assertEqual(d["cross"]["all"]["n"], 5750)
        self.assertEqual(d["lost"]["all"]["positivePairs"], 81)
        for k in ("cross", "lost"):
            e = json.loads(WEIGHTS.with_name("Contrastes433.json").read_text())
            self.assertAlmostEqual(d[k]["all"]["brier"], e[k]["all"]["full"]["brier"])


if __name__ == "__main__":
    unittest.main()
