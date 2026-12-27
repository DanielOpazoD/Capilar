"""Invariantes que no requieren consultar la evaluación final."""

import unittest
import numpy as np
import torch
from train183 import Net
from datos180 import ROOT
from comparar185 import compare
from reloj180 import predict
from evidencia182 import logistic, apply
from lectura184 import branches, expansion


class Tests(unittest.TestCase):
    def test_separacion(self):
        torch.set_num_threads(1)
        torch.manual_seed(5)
        x = torch.randn(4, 38, 192)
        z = x.clone()
        z[:, :, :169].unflatten(2, (13, 13))[..., 4:] *= -1
        z[:, :, 183:] *= -1
        with torch.inference_mode():
            for i in (0, 2, 4, 6):
                net = Net(i).eval()
                a, b = net(x), net(z)
                self.assertEqual(a.shape, (4, 39))
                self.assertEqual(bool((a != b).any()), net.dense)
                torch.testing.assert_close(a[0], net(x[:1])[0], atol=1e-5, rtol=1e-5)

    def test_umbrales(self):
        r = dict(T=4.0, start=2.0, a=dict(onset=2.0, t90=3.5, at=6.0))
        self.assertEqual(compare(r, "a"), (0.5, False))
        self.assertTrue(compare(dict(r, T=None), "a")[1])
        self.assertTrue(compare(dict(r, start=2.1), "a")[1])
        self.assertFalse(compare(dict(r, a=None), "a")[1])

    def test_riesgo(self):
        x = np.arange(200).reshape(100, 2)
        z = apply(x, logistic(x, x[:, 0] > 100, 5))
        self.assertTrue(np.all(np.diff(z) > 0))
        b = dict(
            high=np.array([False, True]),
            cross=np.ones(2),
            acc=np.ones(2),
            tail=np.ones(2),
        )
        keep = expansion(b, dict(cross=0.1, accuracy=0.2, tail=0.9))
        np.testing.assert_array_equal(keep, [False, True])

    def test_tiempo(self):
        a = dict(
            t178=np.array([2.0, 4.0]),
            when=np.array([2.02, 5.0]),
            window=np.array([2.2, 5.0]),
            support=np.ones((2, 9)),
            optical=np.ones((2, 8)),
            strict=np.ones(2),
        )
        model = dict(
            mode=180,
            prior=[0.0, 0.0, 0.0],
            mu=np.zeros(10),
            sd=np.ones(10),
            beta=np.zeros((11, 3)),
        )
        date, w = predict(a, model)
        np.testing.assert_allclose(w.sum(1), 1)
        self.assertGreater(w[1, 0], w[0, 0])
        self.assertLess(np.max(abs(date - a["t178"])), 0.38)

    def test_celdas(self):
        from atlas181 import detail
        from mascara181 import clean
        from campo168 import extra

        x = np.random.default_rng(39).uniform(20, 210, size=(5, 39, 150, 4)).astype("f")
        x[:, :, :, 3] /= 255
        gran = detail(x)
        compact = np.concatenate(
            [
                gran[:, :, 169:183],
                gran[:, :, :169].reshape(5, 38, 13, 13)[..., :4].reshape(5, 38, 52),
            ],
            2,
        )
        np.testing.assert_allclose(compact.clip(-8, 8), extra(x), atol=3e-6)
        np.testing.assert_allclose(clean(x[:1]), clean(x)[:1], atol=1e-5)
        self.assertTrue(np.isfinite(clean(x)).all())


if __name__ == "__main__":
    unittest.main()
