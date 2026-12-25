import unittest

import numpy as np
import torch
from camara558 import GROUPS, J
from nivel552 import IX
from paneles558 import BLOCKS

from huella565 import ZONE, A, load, project, store, training
from lotes564 import TEST
from train566 import Model, features, train


class Red(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(566)
        cls.x, cls.y = map(torch.tensor, training(31105001))
        cls.net = Model().eval()

    def test_sin_futuro(self):
        with torch.no_grad():
            for arm in range(4):
                a = self.x.clone()
                a[:, 24:] = torch.randn_like(a[:, 24:])
                p = self.net(features(self.x, arm))
                q = self.net(features(a, arm))
                torch.testing.assert_close(p[:, :24], q[:, :24], atol=1e-6, rtol=0)

    def test_una_toma(self):
        with torch.no_grad():
            for arm in range(4):
                p = self.net(features(self.x, arm))
                for k in (0, 4, 8):
                    a = self.net(features(self.x[k : k + 1], arm))
                    torch.testing.assert_close(p[k : k + 1], a, atol=1e-5, rtol=0)

    def test_ancla_propia(self):
        self.assertEqual(len(set(ZONE)), 13)
        np.testing.assert_allclose(A.sum(1), 1, atol=1e-6)
        seed = 31105001
        with np.load(store(seed)) as f:
            a, b = f["x"], f["raw"]
        w = load(seed)[1]
        b[:, IX[J][24:]] = 77
        a[:, IX[J][24:]] = 88
        u = project(a, b, w, self.x.numpy()[:, :, :120])
        np.testing.assert_allclose(
            u[:, :24], self.x.numpy()[:, :24], atol=2e-5, rtol=1e-5
        )

    def test_separacion(self):
        all_ids = (
            GROUPS["entrena"]
            + GROUPS["ajuste"]
            + BLOCKS["forma"]
            + BLOCKS["epoca"]
            + BLOCKS["margen"]
        )
        for start, n in TEST.values():
            all_ids += list(range(start, start + n))
        self.assertEqual(len(all_ids), len(set(all_ids)))

    def test_entrenamiento(self):
        data = {k: [self.x, self.y] for k in ["entrena", "verifica"]}
        for index in range(0, 16, 4):
            params, meta = train(index, data, "cpu", 2, 8, 10)
            self.assertTrue(all(np.isfinite(a).all() for a in params.values()))
            self.assertTrue(np.isfinite(meta["best"]))


if __name__ == "__main__":
    unittest.main()
