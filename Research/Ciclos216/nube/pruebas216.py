"""Pruebas locales sin Google Cloud, sin archivos de entrenamiento ni del examen."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inferir216
from train216 import Net, objective, pair_contrast, paired_degradation, quantize


class Tests216(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(216)

    def test_factores(self):
        for i in range(8):
            m = Net(i)
            self.assertEqual(m.ranking, i in (2, 3, 6, 7))
            self.assertEqual(m.degradation, i >= 4)
            self.assertEqual(sum(q.numel() for q in m.parameters()), 299833)

    def test_contraste(self):
        logits = torch.zeros((4, 39), requires_grad=True)
        with torch.no_grad():
            logits[0, 38] = 2
            logits[1, 38] = -2
        score = pair_contrast(logits, 2)
        # El logit del evento solo depende del cociente frente al no cruce.
        torch.testing.assert_close(
            score, pair_contrast(logits + torch.arange(4)[:, None], 2)
        )
        score.backward()
        bad, good, neg_bad, neg_good = logits.grad[:, 38]
        self.assertGreater(bad.item(), good.item())
        self.assertGreater(good.item(), 0)
        self.assertLess(neg_good.item(), 0)
        torch.testing.assert_close(bad, -neg_bad)
        torch.testing.assert_close(good, -neg_good)

    def test_direccion(self):
        logits = torch.zeros((2, 39))
        logits[0, 38] = 1
        self.assertGreater(pair_contrast(logits, 1), pair_contrast(logits.flip(0), 1))

    def test_cuantizacion(self):
        rest = torch.full((8, 1, 15, 3), 0.4)
        signal = torch.zeros((8, 38, 15, 3))
        for levels in (127.0, 255.0):
            torch.testing.assert_close(quantize(signal, rest, levels), signal)
            # El redondeo virtual conserva señales que implicarían saturación.
            extreme = signal + 8
            torch.testing.assert_close(quantize(extreme, rest, levels), extreme)

    def test_artefactos(self):
        batch = torch.randn(96, 38, 92) * 0.15
        batch[24:48] = batch[:24]
        orig = batch.clone()
        state = torch.random.get_rng_state()
        a = paired_degradation(batch, torch.Generator().manual_seed(42))
        self.assertTrue(torch.equal(torch.random.get_rng_state(), state))
        b = paired_degradation(batch, torch.Generator().manual_seed(42))
        self.assertTrue(torch.equal(a, b))
        self.assertTrue(torch.equal(a[:24], a[24:48]))
        self.assertTrue(torch.equal(batch, orig))
        changes = (a != batch).any(-1).sum(-1)
        self.assertTrue((changes == 0).any())
        self.assertTrue((changes == 1).any())
        self.assertTrue((changes > 1).any())
        temporal = (a[:, :, 66:] != batch[:, :, 66:]).any(-1)
        self.assertLessEqual(temporal.sum(-1).max().item(), 1)
        self.assertFalse(temporal[:, [0, -1]].any())

    def test_gradiente(self):
        x = torch.randn(16, 38, 92) * 0.01
        y = torch.zeros(16, 44)
        y[:4, 0] = 1
        y[:4, 1] = torch.tensor([1.0, 3.0, 6.0, 8.0])
        y[4:8, 4] = 1
        for i in (0, 2, 4, 6):
            m = Net(i)
            score = objective(m, x, y)
            self.assertTrue(torch.isfinite(score))
            score.backward()
            for k, p in m.named_parameters():
                self.assertIsNotNone(p.grad, k)
                self.assertTrue(torch.isfinite(p.grad).all(), k)

    def test_lector(self):
        x = torch.randn(5, 38, 92) * 0.1
        nets = [Net(i).eval() for i in range(8)]
        with patch.object(inferir216, "network", side_effect=lambda i: nets[i]):
            z = inferir216.infer(x)
            self.assertEqual(z.shape, (5, 4, 156))
            self.assertEqual(inferir216.infer(x[:0]).shape, (0, 4, 156))
            np.testing.assert_allclose(z[:, :, :39].sum(-1), 1, atol=1e-6)
            np.testing.assert_allclose(z[0], inferir216.infer(x[:1])[0], atol=1e-5)
            q = z[:, :, 42:].reshape(5, 4, 38, 3)
            self.assertTrue((np.diff(q, axis=-1) >= 0).all())
            with self.assertRaises(ValueError):
                inferir216.infer(x[:, :, :91])
            x[0, 0, 0] = torch.nan
            with self.assertRaises(ValueError):
                inferir216.infer(x)


if __name__ == "__main__":
    unittest.main()
