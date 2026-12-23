"""Comprobaciones de entrenamiento y lectura sin consultas al banco de prueba."""

import json
import unittest

import numpy as np
import torch

from datos393 import Z, pairs
from inferir393 import BINS, predict, raw, summarize
from verificar393 import verify


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        verify()
        cls.x = np.load(Z / "features.npy", allow_pickle=False, mmap_mode="r")[
            :7
        ].copy()
        cls.data = np.load(Z / "nube/banco393.npz", allow_pickle=False)

    def test_matched(self):
        for k in ("entrena", "verifica"):
            y = self.data[k + "_label"]
            mate = y[:, -1].astype(int)
            pos = np.where((y[:, 0] > 0) & (mate >= 0))[0]
            self.assertGreater(len(pos), 100)
            self.assertTrue((y[mate[pos], 1] == 1).all())
            self.assertTrue((y[mate[pos], 2] == y[pos, 2]).all())
            np.testing.assert_array_equal(mate[mate[pos]], pos)

    def test_negative(self):
        r = {
            "seed": 1,
            "light": "x",
            "family": "doble",
            "case": "llega",
            "T": 7,
            "sha": "a",
            "latent": [1, 0.5, 0.1, 0],
        }
        s = dict(r, case="detenida", T=None, latent=[1, 0.5, 0.12, 0.12], sha="b")
        self.assertEqual(pairs([r, s]).tolist(), [1, 0])
        for update in (
            {"seed": 2},
            {"light": "z"},
            {"family": "origen"},
            {"sha": "a"},
            {"latent": [0.8, 0.6, 0.12, 0.12]},
        ):
            self.assertEqual(pairs([r, dict(s, **update)]).tolist(), [-1, -1])

    def test_partitions(self):
        rows = json.loads((Z / "previos.json").read_text())
        a = {r["seed"] for r in rows[:6944]}
        b = {r["seed"] for r in rows[6944:]}
        self.assertFalse(a & b)
        idx = np.load(Z / "calibra.npy", allow_pickle=False)
        self.assertTrue(all(i >= 6944 and not int(rows[i]["seed"]) % 2 for i in idx))

    def test_solo(self):
        one = predict(self.x[:1])[0]
        full = predict(self.x)[0]
        for k in full:
            for v in full[k]:
                np.testing.assert_allclose(one[k][v], full[k][v], atol=2e-5)

    def test_invalid(self):
        other = self.x.copy()
        other[0, 0, 0] = np.nan
        for val in [other, self.x[:, :37], self.x[:, :, :71]]:
            with self.assertRaises(ValueError):
                raw(val)

    def test_posterior(self):
        for r in predict(self.x):
            for a in r.values():
                self.assertAlmostEqual(sum(a["density"]), 1)
                self.assertAlmostEqual(sum(a["density"][30:]), a["p8"])
                self.assertTrue(0 <= a["utility"] <= a["event"] + 1e-8)
                self.assertTrue(a["low"] <= a["median"] <= a["high"])

    def test_boundaries(self):
        z = np.zeros((16, 3, 118))
        z[:, :, 2] = 80
        for i, t in enumerate([7, 8, 9.75]):
            z[:, i, 3 + np.where(BINS == t)[0][0]] = 80
        a = summarize(z, {"timing": 1, "classes": 1})
        for i, r in enumerate(a):
            v = r["conjunto"]
            self.assertAlmostEqual(v["utility"], 1)
            self.assertEqual(v["best"] >= 8, i != 0)


if __name__ == "__main__":
    unittest.main()
