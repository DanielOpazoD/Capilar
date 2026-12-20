import unittest

import numpy as np
import torch

from banco81 import HOME
from entrenar81 import assign, prepare
from inferir81 import check, predict
from red81 import HORIZONS, Net, compare, draw, loss


class Competencia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.bank = prepare("cpu", HOME)
        torch.manual_seed(8102)
        cls.models = [Net(i) for i in range(12)]

    def test_design(self):
        self.assertEqual(
            sorted(i for g in range(2) for w in range(3) for i in assign(g, w)),
            list(range(12)),
        )
        for m in self.models:
            v = loss(m, *draw(self.bank["entrena"], 12))
            v.backward()
            self.assertTrue(torch.isfinite(v))
            if m.family:
                self.assertGreater(m.forecast[2].weight.grad.abs().sum().item(), 0.0)

    def test_maturity(self):
        truth = torch.zeros(1, 38, 13, 3)
        pred = torch.zeros(1, 38, 13, 3, 3, 2)
        pred[:, 7, :, :, :, 1] = 1
        err = compare(truth, pred)
        self.assertEqual(err[..., 0].sum().item(), 0.0)
        for j, k in enumerate(HORIZONS):
            self.assertEqual(torch.nonzero(err[0, :, j, 1]).ravel().tolist(), [7 + k])

    def test_prefix(self):
        self.assertEqual(len(check([m.eval() for m in self.models])), 4)

    def test_single(self):
        x = self.bank["verifica"][0][:6].numpy()
        nets = [m.eval() for m in self.models[::3]]
        p, e = predict(nets, x)
        q, f = predict(nets, x[1:2])
        np.testing.assert_allclose(p[1:2], q, atol=1e-5)
        np.testing.assert_allclose(e[1:2], f, atol=1e-5)

    def test_invalid(self):
        x, y = draw(self.bank["entrena"], 12)
        y[:, 0] = 0
        for m in self.models[::3]:
            self.assertEqual(float(loss(m, x, y).detach()), 0.0)


if __name__ == "__main__":
    unittest.main()
