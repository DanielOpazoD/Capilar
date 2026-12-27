"""Pruebas unitarias. No requieren películas ni acceso a la nube."""

import unittest

import numpy as np
import torch

import atlas80
import red80
from entrenar80 import assign
from experto80 import accept
from inferir80 import predict


class Test(unittest.TestCase):
    def test_design(self):
        self.assertEqual(
            sorted(i for g in range(3) for w in range(3) for i in assign(g, w)),
            list(range(18)),
        )
        np.testing.assert_array_equal(red80.GRID, atlas80.GRID)
        self.assertEqual(len(np.unique(atlas80.GRID, axis=0)), 127)
        self.assertEqual(
            [red80.layout(i)[0] for i in range(9)],
            [13, 37, 61, 127, 13, 37, 61, 127, 61],
        )

    def test_time(self):
        torch.set_num_threads(1)
        torch.manual_seed(200)
        x = torch.rand(6, 39, 150, 4) * 200
        z = x.clone()
        z[:, 23:] = 255 - z[:, 23:]
        for i in (0, 6, 7, 8, 15, 16):
            m = red80.Net(i).eval()
            with torch.no_grad():
                a = m(x)[0]
                b = m(z)[0]
                # Future changes from bin 22. Logits through bin 19 use at most bin 21.
                torch.testing.assert_close(a[:, :20], b[:, :20], atol=1e-6, rtol=0)
                np.testing.assert_allclose(
                    predict([m], x, 5), predict([m], z, 5), atol=1e-6
                )
                u = x.clone()
                u[:, :, m.k : 127] = 0
                torch.testing.assert_close(m(u)[0], a)
                self.assertGreater((m(z)[1] - m(x)[1]).abs().max().item(), 0)

    def test_gate(self):
        r = dict(cut=1.0)
        for z in (None, [4, 1, 1], [3, 2, 0]):
            self.assertIsNone(accept(1, z, r)[0])
        self.assertEqual(accept(2, [4, 2, 1], r)[0], dict(t90=4, onset=2, at=11.9))


if __name__ == "__main__":
    unittest.main()
