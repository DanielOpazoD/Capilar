import unittest

import numpy as np
import torch
from observacion570 import features as old

from banco576 import BLOCKS, family, pack
from observacion576 import features as full
from train577 import Model, features, train

torch.set_num_threads(2)


class Verifica(unittest.TestCase):
    def test_prefijo(self):
        for _, _, _, z, q, g in family(5760515):
            np.testing.assert_allclose(
                old(z[:101], q[:101], g[:101]), full(z, q, g)[:81], atol=1e-6
            )

    def test_tiempos(self):
        for seed in range(5760100, 5760120):
            x, y = pack(seed)
            self.assertEqual(x.shape, (8, 101, 60))
            self.assertTrue(y[0, 81 + 1] >= 0.9 and y[1, 82] < 0.9 and y[7, 82] < 0.9)
            k = np.flatnonzero(y[0, 2:] >= 0.9)[0]
            self.assertLessEqual(abs(y[0, 1] - k / 10), 0.10001)

    def test_exclusion(self):
        groups = [set(range(a, a + n)) for a, n in BLOCKS.values()]
        self.assertEqual(sum(map(len, groups)), len(set.union(*groups)))

    def test_aislado(self):
        x, y = map(torch.from_numpy, pack(5760001))
        for arm in range(4):
            net = Model(arm).eval()
            with torch.no_grad():
                initial = net(features(x, arm))[0]
                u = x.clone()
                u[1:] = 0
                if arm % 2 == 0:
                    u[:, 81:] = 0
                torch.testing.assert_close(initial[0], net(features(u, arm))[0][0])
            _, card = train(
                arm * 4, {"entrena": (x, y), "verifica": (x, y)}, "cpu", 3, 8, 30
            )
            self.assertEqual(card["steps"], 3)


if __name__ == "__main__":
    unittest.main()
