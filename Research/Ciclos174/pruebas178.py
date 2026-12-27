"""Pruebas unitarias sin examen ni entrenamiento."""

import unittest
import numpy as np
import torch
from datos174 import AXIS, ROOT
from train174 import Net
from decision177 import action, realized, fit_wait, wait, combine
from metricas179 import compare
from reloj178 import summary
from lector178 import display
from contrastes178 import scores


class Tests(unittest.TestCase):
    def test_prefix(self):
        torch.set_num_threads(1)
        torch.manual_seed(174)
        for j in [0, 2, 4, 6]:
            m = Net(j).eval()
            with torch.inference_mode():
                x = torch.randn(38, 38, 244)
                x[1:] = x[0].clone()
                mask = torch.arange(38)[None, :] >= torch.arange(38)[:, None]
                x[1:][mask[1:]] *= 10
                logits, aux, offset = m(x)
                for i in range(1, 38):
                    for arr in [logits, aux, offset]:
                        torch.testing.assert_close(
                            arr[0, :i], arr[i, :i], atol=2e-6, rtol=1e-5
                        )
                self.assertGreater((logits[0] - logits[1]).abs().max().item(), 0.01)

    def test_censor(self):
        p = np.zeros((1, 38, 39))
        p[:, :, 38] = 1
        a = action(p)
        self.assertFalse(a["action"].any())
        self.assertFalse(a["past"].any())
        self.assertEqual(max(scores(p, np.array([38]))["orden"]), 0)

    def test_only_future(self):
        p = np.zeros((1, 38, 39))
        p[:, :, 28] = 1
        a = action(p)
        self.assertFalse(a["action"][0, :28].any())
        self.assertEqual(a["action"][0, -1], 1)
        self.assertLess(abs(a["when"][0, -1] - AXIS[28] + 0.125), 0.50)

    def test_wait(self):
        p = np.zeros((80, 38, 39))
        p[:, :, 28] = 1
        t = np.full(80, AXIS[28] - 0.125)
        a = action(p)
        gains, choose = wait(a, fit_wait(a, t, t))
        self.assertEqual(gains.shape, (80, 36))
        self.assertTrue(choose[:, 26].all())
        self.assertFalse(choose[:, 33:].any())
        self.assertTrue((realized(a, t, np.full(80, np.inf))[:, -1] == -20).all())

    def test_mixture(self):
        p = np.zeros((3, 38, 39))
        p[:, :, 32] = 1
        u = p[:, :, ::-1]
        z = combine(dict(n=p, f=u), dict(alpha=0.4, power=1))
        np.testing.assert_allclose(z.sum(2), 1)
        self.assertAlmostEqual(float(z[0, 1, 6]), 0.4)
        out = summary(z[:, -1])
        self.assertGreater(out[3][0], 6)
        self.assertLess(out[4][0], 0.61)

    def test_strict(self):
        def score(r, e):
            return compare(dict(r, event=e), "event")

        r = dict(T=4.0, start=3.0)
        event = dict(t90=3.5, onset=3.0, at=7.0)
        self.assertEqual(score(r, event), (0.5, False))
        self.assertTrue(score(r, dict(event, at=6.9))[1])
        self.assertTrue(score(dict(r, T=None), event)[1])
        self.assertFalse(score(r, None)[1])

    def test_display(self):
        self.assertEqual(display(dict(event=dict(t90=8.9))), "≥8 s")
        self.assertIn("Sin cifra", display(dict(event=None, reason="sin perfil")))

    def test_fitted_networks(self):
        if not (ROOT / "nube/pesos/7.npz").exists():
            self.skipTest("Faltan los pesos")
        from inferencia174 import neural

        x = np.random.default_rng(174).normal(size=(38, 38, 244)).astype("f")
        x[1:] = x[0].copy()
        for i in range(1, 38):
            x[i, i:] *= -1
        d = neural(x)
        for v in [d["n"], d["residual"], d["offset"]]:
            for i in range(1, 38):
                np.testing.assert_allclose(v[0, :i], v[i, :i], atol=3e-6)
        np.testing.assert_allclose(d["n"].sum(-1), 1, atol=1e-6)


if __name__ == "__main__":
    unittest.main()
