"""Pruebas con entradas artificiales y sin acceso al examen."""

import unittest
import numpy as np
import torch
import hazard200 as h
from train201 import Net, objective
from comparar203 import report, interventions, evaluate, KEYS
from fusion202 import approve
from lector202 import prefixes


class Tests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(14)

    def test_survival(self):
        z = torch.tensor([[0.0, 0.0, 0.0]])
        p = h.probabilities(z)
        torch.testing.assert_close(p, torch.tensor([[0.5, 0.25, 0.125, 0.125]]))
        event, at = h.target(
            torch.tensor([[1.0, 0.73], [0.0, -1.0], [1.0, 0.5], [1.0, 9.85]])
        )
        self.assertEqual(event.sum(1).tolist(), [1, 0, 1, 0])
        self.assertEqual(at.sum(1).tolist(), [2, 38, 1, 38])

    def test_future(self):
        x = torch.randn(2, 38, 92)
        f = h.features(x)
        risk = h.infer_hazard(x)
        for i in range(1, 39):
            y = x.clone()
            y[:, i:] = 32
            torch.testing.assert_close(f[:, :i], h.features(y)[:, :i], rtol=0, atol=0)
            np.testing.assert_array_equal(risk[:, :i], h.infer_hazard(y)[:, :i])

    def test_static(self):
        x = torch.randn(2, 1, 92).expand(-1, 38, -1)
        f = h.features(x)
        torch.testing.assert_close(f, f[:, :1].expand_as(f))

    def test_prefix_raw(self):
        x = np.random.default_rng(14).uniform(0, 255, (2, 39, 150, 4)).astype("f")
        a = prefixes(x, [1.0, 2.0])
        x[:, 12:] = 0
        b = prefixes(x, [1.0, 2.0])
        for p, q in zip(a, b):
            self.assertEqual(p["hzPrefix"][:11], q["hzPrefix"][:11])

    def test_networks(self):
        x = torch.randn(16, 38, 92)
        y = torch.ones(16, 4)
        y[4:8, 0] = 0
        for i in [0, 2, 4, 6]:
            m = Net(i).eval()
            v = objective(m, x, y)
            v.backward()
            self.assertTrue(all(torch.isfinite(w.grad).all() for w in m.parameters()))
            z, r, _, _ = m(x, True)
            self.assertTrue(torch.isfinite(r).all())
            torch.testing.assert_close(m(x.flip(0)).flip(0), z, rtol=1e-4, atol=2e-5)
            self.assertTrue((r[:, 0] <= r[:, 1]).all())
            self.assertTrue((r[:, 1].sigmoid() <= 1 - z.softmax(1)[:, -1] + 2e-6).all())

    def test_guard(self):
        d = dict(
            eligible=np.ones(5, bool),
            accepted=np.zeros(5, bool),
            guard=np.array([0, 0.1, 0, 0, 0]),
            trust=np.ones(5),
        )
        s = np.ones((5, 3)) * 6
        s[2:] -= np.eye(3) * 5
        rule = dict(cross=3, safe=3, hit=2, guard=0.05, trust=0.3, veto=1.0)
        self.assertEqual(
            approve(d, s, rule).tolist(), [True, False, False, False, False]
        )

    def test_thresholds(self):
        def row(i, t, estimate, announce):
            return dict(
                seed=i,
                key=i,
                T=t,
                start=1,
                p=None if not estimate else dict(t90=estimate, onset=1, at=announce),
            )

        rows = [
            row(1, 4, 4.5, 6),
            row(2, 4, 4.49, 5),
            row(3, 4, 3, 7),
            row(4, None, 4, 6),
            row(5, 4, 4, 4.9),
            row(6, 4, None, 0),
        ]
        q = report(rows, "p")
        self.assertEqual(
            [q[k] for k in ["positive", "controls", "valid", "hit", "fp", "large"]],
            [5, 1, 3, 1, 2, 1],
        )
        self.assertEqual(report([], "p")["mae"], None)

    def test_arms(self):
        p = np.full((4, 41), 1 / 39)
        result = interventions(
            [
                dict(T=6.2, predictions=p, hazard=p[0, :39]),
                dict(T=None, predictions=p, hazard=p[0, :39]),
            ]
        )
        self.assertEqual(result["conditionalMAE"]["zones"], 0)
        self.assertEqual(result["brier"]["mix"], 0)


if __name__ == "__main__":
    unittest.main()
