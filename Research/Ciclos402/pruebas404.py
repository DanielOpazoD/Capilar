"""Verificación de arquitectura en CPU y de las divisiones por mano."""

import json
import unittest

import numpy as np
import torch

from datos402 import V, split
from inferir402 import raw, summarize
from nube.entrenar402 import assign
from train402 import Model, objective


class Net(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(402)
        self.x = torch.randn(4, 38, 124)
        self.y = torch.zeros((4, 42))
        self.y[:, 0] = torch.tensor([7.0, 8.0, 0.0, 0.0])
        self.y[2:, 1] = 1

    def test_workers(self):
        self.assertEqual(
            sorted(i for a in (0, 1) for b in (0, 1) for i in assign(a, b)),
            list(range(16)),
        )

    def test_blind(self):
        for restored in (False, True):
            model = Model(restored, True).eval()
            z = self.x.clone()
            z[:, :, 108:] = 0
            pred = torch.cat(model(self.x), 1)
            self.assertEqual(tuple(pred.shape), (4, 208))
            self.assertEqual(torch.equal(pred, torch.cat(model(z), 1)), not restored)
            torch.testing.assert_close(
                pred[:1], torch.cat(model(self.x[:1]), 1), atol=1e-5, rtol=1e-5
            )

    def test_specialist(self):
        for focused in (False, True):
            model = Model(True, focused)
            objective(model, self.x, self.y, paired=2, ranking=True).backward()
            self.assertEqual(model.near[0].weight.grad is not None, focused)

    def test_input(self):
        for x in (np.ones((1, 38, 123)), np.full((1, 38, 124), np.nan)):
            with self.assertRaises(ValueError):
                raw(x)

    def test_specialists_only(self):
        cal = {"classes": 1, "timing": 1, "side": 1, "near": 1}
        a = np.zeros((16, 1, 208))
        a[:8, :, 207] = 80
        a[8:, :, 202] = 80
        z = summarize(a, cal)[0]["conjunto"]
        self.assertAlmostEqual(z["near"], 1.0)
        self.assertAlmostEqual(z["nearTime"], 7.75)
        a[:8, :, 207] = -20
        self.assertEqual(z, summarize(a, cal)[0]["conjunto"])
        a[8:, :, 207] = 120
        self.assertLess(summarize(a, cal)[0]["conjunto"]["near"], 1e-4)

    def test_split(self):
        seen = {}
        rows = json.loads((V / "previos.json").read_text())
        for i, r in enumerate(rows):
            g = split(i, r["seed"])
            self.assertEqual(seen.setdefault(r["seed"], g), g)
            if i >= 8744:
                self.assertEqual(g, "politica")
        with np.load(V / "nube/banco402.npz") as d:
            y = d["entrena_label"]
            pairs = np.where(y[:, -1] >= 0)[0]
            mates = y[pairs, -1].astype(int)
            np.testing.assert_array_equal(y[mates, -1], pairs)
            self.assertTrue(np.all(y[pairs, 1] != y[mates, 1]))
            self.assertTrue(np.all(y[pairs, 2] == y[mates, 2]))


if __name__ == "__main__":
    unittest.main()
