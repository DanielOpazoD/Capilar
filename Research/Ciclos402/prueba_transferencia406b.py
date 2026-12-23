"""Comprueba la proyección sobre el mismo original y las estadísticas guardadas."""

import json
import unittest

import numpy as np

from original406b import projection
from transferencia406b import HERE, bootstrap, summarize, transfer


class Tests(unittest.TestCase):
    def test_projection(self):
        x = np.array([2.0, 4.0, 5.0])
        for mult in [-2, 0, 0.25, 1.0, 3.0]:
            s = projection(x, mult * x)
            self.assertAlmostEqual(s["gain"], mult)
            self.assertAlmostEqual(s["cosine"], np.sign(mult))
        self.assertIsNone(projection(x * 0, x)["gain"])

    def test_mean(self):
        gen = np.random.default_rng(406)
        a = gen.normal(1, 2, size=(45, 6, 6, 3)).astype("f")
        b = gen.normal(-3, 5, size=a.shape).astype("f")
        r = {"image": projection(a, b), "mean": projection(a.mean(0), b.mean(0))}
        q = projection(a, np.broadcast_to(b.mean(0), a.shape))
        np.testing.assert_allclose(
            transfer(r, "mean"), [q["gain"], q["cosine"]], atol=1e-6
        )

    def test_reproduce(self):
        record = json.loads((HERE / "Transferencia406b.json").read_text())
        self.assertEqual(record["all"], summarize(record["pairs"]))
        self.assertEqual(record["bootstrap"], bootstrap(record["pairs"]))
        self.assertEqual(record["all"]["n"], 192)
        self.assertEqual(record["all"]["18"]["never"], 0)
        self.assertEqual(record["all"]["28"]["never"], 8)
        for r in record["pairs"]:
            for k in ("18", "28"):
                if r[k]["delay"] is None:
                    self.assertEqual(r[k]["image"]["gain"], 0)
                    self.assertEqual(r[k]["mean"]["gain"], 0)
                else:
                    self.assertGreaterEqual(r[k]["delay"], 0)


if __name__ == "__main__":
    unittest.main()
