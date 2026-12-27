import unittest

import numpy as np
import torch

from banco590 import BLOCKS, pack
from fisica590 import family
from optica590 import observe
from train591 import Model, features, supervision, train

torch.set_num_threads(2)


class Metodos(unittest.TestCase):
    def test_corte_y_aislamiento(self):
        x, _y, _ = pack((5910004, "entrena"))
        t = torch.tensor(x)
        for arm, n in enumerate((4, 12, 20, 24)):
            v = t.clone()
            v[:, :, n:] = torch.nan
            a = features(t, arm)
            self.assertTrue(torch.equal(a, features(v, arm)))
            self.assertTrue(torch.allclose(a[:1], features(t[:1], arm)))
            out = Model(arm)(a)
            self.assertEqual(out[1].shape, (8, 101))
            self.assertTrue(torch.isfinite(supervision(out[2], t)))

    def test_lector(self):
        for k, d, p, z, q, pos, c in family(5910002):
            a = observe(z, q, pos, c)
            b = observe(z, q, pos)
            np.testing.assert_array_equal(a[:, :20], b[:, :20])
            np.testing.assert_array_equal(b[:, 20:], 0)
            self.assertTrue(np.isfinite(a).all())
            u = z + np.arange(63).reshape(21, 3) * 0.018
            np.testing.assert_allclose(
                a[:, :20], observe(u, q, pos)[:, :20], atol=0.00011
            )

    def test_splits(self):
        all_ids = [s + i for s, n in BLOCKS.values() for i in range(n)]
        self.assertEqual(len(all_ids), len(set(all_ids)))

    def test_minimo(self):
        data = {
            k: [torch.from_numpy(a) for a in pack((BLOCKS[k][0], k))[:2]]
            for k in ("entrena", "verifica")
        }
        for arm in range(4):
            _state, card = train(4 * arm, data, "cpu", 1, 8, 2)
            self.assertEqual(card["chosen"], 1)
            self.assertTrue(np.isfinite(card["best"]))


if __name__ == "__main__":
    unittest.main()
