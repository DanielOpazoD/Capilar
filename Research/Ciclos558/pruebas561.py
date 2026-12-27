"""Pruebas reproducibles en desarrollo. No abrir las manos nuevas de examen."""

import unittest

import numpy as np
import torch

import densidad561 as d
from camara558 import GROUPS, T, store
from onda import train562 as net
from optica559 import labels, load
from paneles558 import BLOCKS
from referencia559 import reference
from secuencia560 import clip


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        rng = np.random.default_rng(561)
        s = BLOCKS["forma"][0]
        z, ab, m = load(s)
        with np.load(store(s)) as f:
            cls.raw = f["raw"]
            cls.x = f["x"]
        cls.z = z
        cls.ab = ab
        cls.a = torch.tensor(d.read(s))
        y = labels(s, z, m)
        cls.b = torch.tensor(
            np.column_stack([y, np.r_[y[:3, 1], y[:3, 1], np.zeros(3)]]),
            dtype=torch.float32,
        )
        cls.n = rng.normal(size=z.shape)
        cls.n[:, :, 39:48] = z[:, :, 39:48]

    def test_pair(self):
        self.assertEqual(self.b.shape, (9, 237))
        self.assertFalse(self.b[3:, 1].any())
        self.assertTrue(torch.all(self.b[:3, -1] == self.b[3:6, -1]))
        self.assertRaises(AssertionError, labels, BLOCKS["margen"][0], None, None)
        ids = sum([*GROUPS.values(), *BLOCKS.values()], [])
        self.assertEqual(len(ids), len(set(ids)))

    def test_independencia(self):
        np.testing.assert_allclose(reference(self.z), reference(self.n), atol=1e-6)
        for arm in [0, 1]:
            b = self.a.clone()
            b[:, :, 63:] = 1.2
            if arm == 0:
                b[:, :, 42:47] = 1.1
                b[:, :, 60:63] = 2.0
            torch.testing.assert_close(
                net.features(self.a, arm), net.features(b, arm), rtol=0, atol=0
            )

    def test_prefix(self):
        x = self.x.copy()
        raw = self.raw.copy()
        x[:, d.IX[d.J[T > 6]]] = 0
        raw[:, d.IX[d.J[T > 6]]] = 0
        a = d.increments(x, raw, self.ab, clip(self.z, np.full(9, 6.0)))
        np.testing.assert_array_equal(a[:, T <= 6], self.a.numpy()[:, T <= 6])
        net0 = net.Model().eval()
        for arm in range(4):
            u = net0(net.features(torch.tensor(a), arm))[:, T <= 6]
            v = net0(net.features(self.a, arm))[:, T <= 6]
            torch.testing.assert_close(u, v, rtol=0, atol=0)

    def test_optimizar(self):
        for arm in range(4):
            batch = self.a, self.b
            params, card = net.train(
                arm * 4, dict(entrena=batch, verifica=batch), "cpu", 2, 16, 180.0
            )
            self.assertTrue(all(np.isfinite(v).all() for v in params.values()))
            self.assertTrue(np.isfinite(card["best"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
