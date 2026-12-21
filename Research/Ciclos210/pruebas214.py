"""Pruebas mecánicas antes de examinar los videos."""

import numpy as np
import torch
import unittest
from train213 import Net, objective, stabilize
from incertidumbre204 import curve, interval, calibrate
from rasgos205 import describe
from fusion214 import take, estimate
from confirmar211 import decide
from temporal215 import run
from comparar215 import summary, auc, ece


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

    def test_closure(self):
        data = np.random.default_rng(1121).uniform(0, 255, (3, 39, 150, 4)).astype("f")
        a = run(data, [1.0, 2.0, 3.0])
        for k in [1, 4, 7, 10, 16, 20, 24, 30, 37]:
            alt = data.copy()
            alt[:, k + 1 :] = 0
            b = run(alt, [1.0, 2.0, 3.0])
            for left, right in zip(a, b):
                np.testing.assert_array_equal(
                    left["curve211"][:k], right["curve211"][:k]
                )

    def test_wait(self):
        z = np.zeros((3, 38, 4))
        z[:, :, 1] = 2.25
        z[:, :, 0] = 10
        z[1, :, 0] = -2
        z[2, :, 1] = 9.68
        a, dates = decide(z, np.zeros((3, 39)), 6, True)
        self.assertEqual(a.tolist(), [9, -1, -1])
        b, _ = decide(z, np.zeros((3, 39)), 6, False)
        self.assertEqual(b.tolist(), [37, -1, -1])

    def test_stabilize(self):
        x = torch.zeros(2, 38, 92)
        x[0, 8, 15] = 1
        x[1, 8, 15:66:4] = 1
        y, _, _ = stabilize(x)
        self.assertLess(y[0, 8, 0, 1], 0.10)
        self.assertEqual(float(y[1, 8, 0, 1]), 1.0)

    def test_gate(self):
        d = dict(
            b202=np.array([True, False]),
            b208=np.zeros(2, bool),
            eligible=np.ones(2, bool),
            guard=np.zeros(2),
            near=np.zeros(2),
            trust=np.ones(2),
            dates=np.tile([2, 4, 5, 7], (2, 1)),
        )
        s = np.full((2, 13), 5.0)
        t, accuracy, w = estimate(d, s, 0.12)
        self.assertLessEqual(t[0], 2.18)
        np.testing.assert_allclose(w.sum(1), 1.0)
        r = dict(veto=1, hit=1, safe=1, cross=5, guard=0.05)
        self.assertFalse(take(d, s, accuracy, r).any())
        self.assertTrue(take(d, s, accuracy, dict(r, cross=4)).all())

    def test_serialized_policy(self):
        from fusion214 import predict
        from rutas210 import ROOT, read

        policy = read(ROOT / "Politica.json")
        model = policy["model"]
        n = len(model["cross"]["center"])
        m = len(model["clocks"][0]["center"]) - n
        d = dict(
            features=np.zeros((2, n)),
            local=np.zeros((2, 4, m)),
            dates=np.full((2, 4), 3.0),
            **{k: np.zeros(2, bool) for k in ("b202", "b208", "eligible")},
            **{k: np.zeros(2) for k in ("fast", "slow", "guard", "near", "trust", "seq")},
        )
        accepted, dates, scores, weights = predict(d, policy)
        self.assertFalse(accepted.any())
        self.assertTrue(np.isfinite(scores).all())
        np.testing.assert_allclose(weights.sum(1), 1.0)
        np.testing.assert_allclose(dates, 3.0)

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
