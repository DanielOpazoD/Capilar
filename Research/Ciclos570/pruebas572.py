import unittest

import numpy as np
import torch

from banco571 import BLOCKS, family, pack
from observacion570 import features
from train572 import Model, train
from train572 import features as select


class Red(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(572)
        cls.x, cls.y = map(torch.tensor, pack(5711011))

    def test_separacion(self):
        ids = [s for a, n in BLOCKS.values() for s in range(a, a + n)]
        self.assertEqual(len(ids), len(set(ids)))

    def test_pares(self):
        a = self.x
        torch.testing.assert_close(a[0, :, :46], a[5, :, :46], atol=0, rtol=0)
        torch.testing.assert_close(a[0, :, :40], a[3, :, :40], atol=0, rtol=0)
        self.assertFalse(torch.equal(a[0], a[5]))
        self.assertFalse(torch.equal(a[0], a[3]))
        for k in range(3):
            self.assertTrue(torch.equal(select(a, k)[0], select(a, k)[5]))

    def test_falta_giro(self):
        q = next(iter(family(5711011)))
        x = features(q[3], q[4], q[5] * np.nan)
        self.assertTrue(np.isfinite(x).all())
        self.assertTrue((x[:, 48] == 0).all())

    def test_aislada(self):
        net = Model().eval()
        with torch.no_grad():
            for arm in range(4):
                xx = select(self.x, arm)
                a, b = net(xx)
                u, _v = net(xx[:1])
                torch.testing.assert_close(a[:1], u, atol=1e-5, rtol=1e-5)
                xx[:, 40:] = 0
                _c, d = net(xx)
                torch.testing.assert_close(b[:, :40], d[:, :40], atol=1e-5, rtol=1e-5)

    def test_ajuste(self):
        for i in (0, 4, 8, 12):
            state, card = train(
                i,
                {k: [self.x, self.y] for k in ("entrena", "verifica")},
                "cpu",
                3,
                8,
                10,
            )
            self.assertTrue(np.isfinite(card["best"]) and len(state) > 5)


if __name__ == "__main__":
    unittest.main()
