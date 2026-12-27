"""Pruebas sin abrir el banco de evaluación."""

import unittest
import numpy as np
import torch
from train195 import Net, objective
from curvas194 import shape, fit, TIMES
from comparar197 import report, examine, KEYS, experiments
from fusion196 import time, accept
from datos192 import selected


class Tests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(197)
        torch.set_num_threads(1)

    def test_curves(self):
        np.testing.assert_allclose(shape(np.ones(1)), 0.1, atol=1e-6)
        y = shape(TIMES / 7.0)
        a, _, _ = fit(y, np.full_like(y, 0.02))
        np.testing.assert_allclose(a[:, 0], 7, atol=0.125)
        self.assertTrue(np.all(a[:, 4] > 0))
        b, _, _ = fit(np.maximum(y, 0.11), np.full_like(y, 0.02))
        self.assertTrue(np.all(b[:, 4] <= 0))

    def test_blind(self):
        x = torch.randn(4, 38, 92)
        for j in (0, 2, 4, 6):
            m = Net(j).eval()
            torch.testing.assert_close(m(x)[:1], m(x[:1]), atol=2e-6, rtol=1e-5)
            y = torch.tensor(
                [[1, 5, 1, 0], [0, -1, -1, 0], [1, 2, 3, 0], [0, -1, -1, 0]],
                dtype=torch.float32,
            )
            a = objective(m, x, y)
            y[:, 2:] = torch.randn(4, 2) * 40
            self.assertTrue(torch.equal(a, objective(m, x, y)))
            a.backward()
            self.assertTrue(
                all(
                    p.grad is not None and torch.isfinite(p.grad).all()
                    for p in m.parameters()
                )
            )

    def test_detach(self):
        m = Net(2)
        m(torch.randn(4, 38, 92), aux=True)[1].sum().backward()
        self.assertTrue(all(p.grad is None for p in m.past.parameters()))

    def test_pairs(self):
        f = dict(
            seed=np.array([1, 1, 1, 1, 2]),
            group=np.array([1, 1, 0, 0, 1]),
            y=np.array([[1, 5, 1], [0, -1, -1], [1, 6.1, 3], [0, -1, -1], [0, -1, -1]]),
        )
        self.assertEqual(selected(f).tolist(), [2, 3, 0, 1])

    def test_guard(self):
        d = dict(
            raw=np.zeros((1, 1)),
            base=np.array([5.0]),
            quality=np.array([0.1]),
            ok=np.array([False]),
            prior=np.array([False]),
            keep=np.array([False]),
            guard=np.array([0.0001]),
        )
        c = dict(reg=1, mu=[0.0], sigma=[1.0], beta=[1.0, 0.0])
        self.assertAlmostEqual(time(d, c)[0], 5.028)
        self.assertFalse(accept(d, np.ones((1, 3)) * 100, [1, 1, 1, 0.05, 2])[0])

    def test_boundary(self):
        r = dict(seed=1, key="a", start=2.0, T=3.0, a=dict(t90=3.5, onset=2.0, at=5.0))
        self.assertEqual(report([r], "a")["hit"], 0)
        r["a"]["at"] = 4.99
        self.assertEqual(report([r], "a")["fp"], 1)
        self.assertIsNone(report([], "a")["precision"])

    def test_compare(self):
        rows = []
        for name, n, width, cross in [
            ("173", 96, 10, (0, 2, 6, 7)),
            ("deriva", 48, 4, (0, 2)),
            ("estres", 96, 8, (0, 2, 4, 6)),
        ]:
            for i in range(n):
                for s in range(width):
                    positive = s in cross
                    value = dict(onset=2.0, t90=6.3, at=11.9) if positive else None
                    r = dict(
                        key=len(rows),
                        bank=name,
                        slot=s,
                        seed=name + "-" + str(i),
                        T=6.3 if positive else None,
                        start=2.0,
                        contrast=1 + i % 2,
                    )
                    r.update(dict.fromkeys(KEYS, value))
                    r.update(predictions=[[1 / 39] * 39 + [0.5, 0.5]] * 4)
                    rows.append(r)

        def other(z):
            return [
                r | dict(key=z + i, seed=z + i // 4, group=(i // 2) % 2)
                for i, r in enumerate(rows[-192:])
            ]

        out = examine(rows, other(3000), other(4000))
        self.assertFalse(out["promote"])
        self.assertEqual(
            experiments(rows, other(3000))["groups"]["estres"]["mezcla"]["positive"],
            384,
        )


if __name__ == "__main__":
    unittest.main()
