"""Probar inferencia con datos históricos sin consultar el banco nuevo."""

import unittest

import numpy as np
import torch
from intermedio368 import input_cache

from inferencia374 import batch, load
from matrices372 import tensor


class Relojes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.x = {k: (a[:10], b[:10]) for k, (a, b) in input_cache("oldEstres").items()}

    def test_individuo(self):
        one = {k: (a[1:2], b[1:2]) for k, (a, b) in self.x.items()}
        whole = batch(self.x)[1]
        singleton = batch(one)[0]
        for k in ("central", "multi", "mix"):
            for j in ("d", "t", "p8", "ev", "late", "sd"):
                np.testing.assert_allclose(whole[k][j], singleton[k][j], atol=2e-5)

    def test_luz(self):
        base = torch.from_numpy(tensor(self.x))
        change = base.clone()
        change[:, 1:] = base[:, :1]
        with torch.no_grad():
            for index in range(8):
                net = load(index)
                delta = (net(base)[0] - net(change)[0]).abs().max().item()
                if index < 4:
                    self.assertEqual(delta, 0)
                else:
                    self.assertGreater(delta, 1e-6)

    def test_plano(self):
        inputs = torch.zeros((3, 3, 38, 36))
        with torch.no_grad():
            for index in range(8):
                d, ev, late, logits = load(index)(inputs)
                self.assertTrue(
                    torch.isfinite(
                        torch.cat([d, ev[:, None], late[:, None], logits], 1)
                    ).all()
                )
                self.assertTrue(((d >= 0) & (d <= 1)).all())
                np.testing.assert_allclose(
                    logits.softmax(1).sum(1).numpy(), 1, atol=1e-6
                )


if __name__ == "__main__":
    unittest.main()
