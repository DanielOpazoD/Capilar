"""Pruebas mecánicas antes de examinar los videos."""

import numpy as np
import torch
import unittest
from train207 import Net, objective
from incertidumbre204 import curve, interval, calibrate
from rasgos205 import describe
from fusion208 import approve
from comparar209 import summary, auc, ece


class Tests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(73)

    def test_arms(self):
        x = torch.randn(8, 38, 92)
        y = torch.zeros(8, 44)
        y[:2, 0] = 1
        y[:2, 1] = 5
        y[2:4, 4] = 1
        y[:4, 5] = 1
        y[:4, 6:] = 0.15
        for i in (0, 2, 4, 6):
            m = Net(i).eval()
            loss = objective(m, x, y)
            loss.backward()
            self.assertTrue(
                all(
                    p.grad is not None and torch.isfinite(p.grad).all()
                    for p in m.parameters()
                )
            )
            other = y.clone()
            other[4:, 6:] = 100
            torch.testing.assert_close(loss, objective(m, x, other))
            a, b, _, _, c, d = m(x, True, True)
            torch.testing.assert_close(m(x.flip(0)).flip(0), a, rtol=1e-4, atol=2e-5)
            self.assertTrue((b[:, 0] <= b[:, 1]).all())
            self.assertTrue((d.diff(dim=-1) >= 0).all())

    def test_interval(self):
        z = np.zeros((40, 4, 156))
        z[:, :, 42:] = np.tile([0, 0.10, 0.2], 38)
        y = np.zeros((40, 40))
        y[:, 1] = 1
        y[:, -1] = np.linspace(0.1, 0.5, 40)
        model = calibrate(z, y, np.arange(40) // 2)
        self.assertEqual(model["hands"], 20)
        self.assertEqual(model["calibrationHits"], 19)
        self.assertEqual(interval(z, model).shape, (40, 5, 3))
        self.assertEqual(curve(z)[0].shape, (40, 38))

    def test_light(self):
        x = np.zeros((2, 38, 92))
        t = np.arange(38) / 38
        x[:, :, 15:66:4] = t[:, None]
        x[0, :, 1] = t
        z = describe(x)
        self.assertLess(z[0, 0], 0.001)
        self.assertGreater(z[1, 0], 0.99)
        np.testing.assert_allclose(z[0], describe(x[:1])[0], atol=1e-9)

    def test_shared(self):
        v = np.ones(6, bool)
        d = dict(
            accepted=v,
            eligible=~v,
            guard=np.array([0, 0.8, 0, 0, 0, 0]),
            near=np.array([0, 0, 0.8, 0, 0, 0]),
            trust=np.ones(6),
        )
        s = np.full((6, 3), 7.0)
        s[3, 0] = 3.8
        s[4, 2] = 0
        rule = dict(cross=3.8, near=0.05, guard=0.05, hit=1, safe=2, veto=1)
        for mask in [v, ~v]:
            out = approve(dict(d, accepted=mask, eligible=~mask), s, rule)
            self.assertEqual(out.tolist(), [True, False, False, False, False, True])

    def test_metrics(self):
        rows = [
            dict(T=t, start=0, key=str(i), x=dict(t90=3, at=4, onset=0))
            for i, t in enumerate([None, 5, 3.5, 3.49])
        ]
        v = summary(rows, "x")
        self.assertEqual((v["fp"], v["valid"], v["hit"]), (2, 2, 1))
        p = np.array([0.1, 0.9])
        self.assertAlmostEqual(ece(p, p > 0.5), 0.1)
        self.assertEqual(auc(p, p > 0.5), 1.0)


if __name__ == "__main__":
    unittest.main()
