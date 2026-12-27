import unittest
import numpy as np
import torch

from banco584 import BLOCKS, paired
from train585 import Model, features, train


class Pruebas(unittest.TestCase):
    def test_causas(self):
        for i in range(5840000, 5840012):
            data, labs = paired((i, "entrena"))
            for j in [2, 3, 4, 5, 6]:
                np.testing.assert_array_equal(data[0, :, 0], data[j, :, 0])
            self.assertTrue(labs[0, 82] >= 0.9 and max(labs[1:, 82]) < 0.9)

    def test_grupos(self):
        ids = [i for seed, n in BLOCKS.values() for i in range(seed, seed + n)]
        self.assertEqual(len(ids), len(set(ids)))

    def test_visibilidad(self):
        torch.set_num_threads(2)
        x, y = map(torch.from_numpy, paired((5840001, "entrena")))
        for k in range(4):
            a = features(x, k)
            u = x.clone()
            u[1:] += 1
            if k == 0:
                u[0, :, 1::3] = 0.2
            if k < 2:
                u[0, :, 2::3] = 0.5
            torch.testing.assert_close(a[0], features(u, k)[0])
            m = Model(k).eval()
            torch.testing.assert_close(m(a)[0][0], m(a[:1])[0][0], rtol=1e-5, atol=1e-5)
            w, c = train(
                4 * k, {"entrena": (x, y), "verifica": (x, y)}, "cpu", 3, 8, 30
            )
            self.assertEqual(c["steps"], 3)
            self.assertTrue(all(np.isfinite(z).all() for z in w.values()))


if __name__ == "__main__":
    unittest.main()
