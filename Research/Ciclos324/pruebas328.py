"""Pruebas de independencia y seguridad sobre ejemplos artificiales y desarrollo."""

import unittest

import numpy as np

from desarrollo327 import data
from regla328 import decide, parameters
from senal326 import INPUT, evidence, interrupt, optical, predict


class Tests(unittest.TestCase):
    def test_interrupt(self):
        x = np.random.default_rng(37).normal(size=(2, 38, 92)).astype("f")
        y = interrupt(x, np.array([6.0, 7.0]))
        mask = np.ones(92, bool)
        mask[np.arange(14, 66).reshape(13, 4)[:, :3]] = False
        np.testing.assert_array_equal(x[:, :, mask], y[:, :, mask])
        for i, cut in enumerate([20, 24]):
            np.testing.assert_array_equal(x[i, : cut + 1], y[i, : cut + 1])
            self.assertGreater(np.max(abs(x[i, cut + 1 :] - y[i, cut + 1 :])), 0.1)
        common = np.zeros_like(x)
        common[:, :, 7:10] = x[:, :, 7:10]
        for a in range(14, 66, 4):
            common[:, :, a : a + 3] = common[:, :, 7:10]
        np.testing.assert_array_equal(interrupt(common, np.array([6.0, 7.0])), common)

    def test_batch(self):
        x = np.random.default_rng(328).normal(size=(3, 38, 92)).astype("f")
        p = predict(x)
        self.assertEqual(p.shape, (3, 8, 9))
        np.testing.assert_allclose(p[0], predict(x[:1])[0], atol=2e-5)
        x[1, 3, 7] = np.nan
        with self.assertRaises(ValueError):
            predict(x)

    def test_blind(self):
        a = dict.fromkeys(INPUT, np.zeros(2))
        a.update(profile=np.zeros((2, 38, 92)), arm=["a", "b"])
        with self.assertRaises(ValueError):
            evidence(a)
        z = evidence(optical(a))
        self.assertTrue(np.all(z["p"] == 0))
        with self.assertRaises(ValueError):
            decide(dict(z, seed=[1, 2]), parameters())
        a["start"] = np.array([0, -1])
        with self.assertRaises(ValueError):
            evidence(optical(a))

    def test_policy(self):
        z, _, _, _ = data()
        d = decide(z, parameters())
        existing = z["admitted"].astype(bool)
        keep = d["keep"] & existing
        np.testing.assert_array_equal(d["t"][keep], z["t"][keep])
        self.assertFalse((existing & (z["t"] < 3) & ~keep).any())
        new = d["keep"] & ~existing
        self.assertTrue(np.all(d["hi"][new] < 8))
        for k, v in [("veto", 1), ("lossP", 0), ("risk8", 0.99), ("geom", 0)]:
            blocked = decide(dict(z, **{k: np.full(len(new), v)}), parameters())
            self.assertFalse((blocked["keep"] & ~existing).any())


if __name__ == "__main__":
    unittest.main()
