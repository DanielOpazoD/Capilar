"""Comprobar abstención, integridad, métrica de frontera y evaluación separada de controles."""

import unittest

import numpy as np

from archivo333 import dev
from informe335 import row_stats
from lector334 import display, missing, show
from regla334 import classification, decide, parameters
from senal331 import INPUT, evidence, optical, predict


class Tests(unittest.TestCase):
    def test_time_and_side(self):
        event = {"t90": 7.99, "at": 10.4, "onset": 0.5, "lo": 7.6, "hi": 8.3}
        r = {"T": 8.01, "start": 0.5, "334": event, "side": -1}
        s = row_stats(r, "334")
        self.assertEqual((s[2], s[5], s[7], s[9]), (1, 0, 1, 0))
        r["side"] = 0
        self.assertEqual(row_stats(r, "334")[4], 0)
        self.assertIn("ambos lados", display(r))
        r["T"] = None
        self.assertEqual(row_stats(r, "334")[9], 1)
        r["T"] = 8.3
        r["start"] = 2.5
        self.assertEqual(row_stats(r, "334")[9], 1)
        self.assertIn("Sin lectura", display(missing()))
        self.assertEqual(show(7.99999), "<8 s")
        self.assertEqual(show(8.0), "≥8 s")
        self.assertEqual(show(9.8), "≥8 s")

    def test_contradiction(self):
        v = {"side": np.array([0.1, 0.9, 0.9, 0.1, 0.5])}
        self.assertEqual(
            classification(np.array([7.0, 7.0, 8.0, 8.1, 7.0]), v, 0.6).tolist(),
            [-1, 0, 1, 0, 0],
        )

    def test_blind(self):
        a = dict.fromkeys(INPUT, np.zeros(2))
        a["profile"] = np.zeros((2, 38, 92))
        z = evidence(optical(a))
        self.assertTrue(np.all(z["clock"] == 0))
        with self.assertRaises(ValueError):
            evidence(dict(a, T=[7, 8]))
        with self.assertRaises(ValueError):
            decide(dict(z, format=["rgb", "mp4"]), parameters())
        a["profile"][1, 1, 1] = np.nan
        with self.assertRaises(ValueError):
            evidence(a)

    def test_networks(self):
        x = np.random.default_rng(334).normal(size=(3, 38, 92)).astype("f")
        v = predict(x)
        self.assertEqual(v.shape, (3, 8, 9))
        np.testing.assert_allclose(v[0], predict(x[:1])[0], atol=3e-5)
        x[1, 1, 1] = np.inf
        with self.assertRaises(ValueError):
            predict(x)

    def test_policy(self):
        z, _, _, _ = dev()
        d = decide(z, parameters())
        old = z["admitted"].astype(bool)
        keep = d["keep"]
        low = old & (z["t"] < 3)
        self.assertTrue(low.any())
        self.assertTrue(keep[low].all())
        self.assertTrue(np.array_equal(d["t"][low], z["t"][low]))
        self.assertTrue(np.all(d["lo"][keep] <= d["t"][keep]))
        self.assertTrue(np.all(d["hi"][keep] >= d["t"][keep]))
        for k, v in [
            ("geom", 0),
            ("veto", 1),
            ("available", 0),
            ("hardMin", 0),
            ("floor", 0),
        ]:
            blocked = decide(dict(z, **{k: np.full(len(old), v)}), parameters())
            self.assertFalse((blocked["keep"] & ~old).any())


if __name__ == "__main__":
    unittest.main()
