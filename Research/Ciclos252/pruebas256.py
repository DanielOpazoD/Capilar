"""Contratos que no requieren MP4. Ejecutar con Python unittest."""

import unittest
import numpy as np
from contrafactual254 import evidence, forecast
from gemelos253 import CUT, twins
from metricas257 import ROOT, compare, report
from regla256 import decide


class Counterfactual(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(256)
        cls.x = rng.normal(0, 0.03, (30, 38, 92)).astype("f")
        cls.m = dict(np.load(ROOT / "Modelo254.npz"))
        cls.p = np.array([[i, i + 1, i // 2] for i in range(0, 30, 2)])

    def test_prefix_only(self):
        a, b = twins(self.x, self.p)
        b[:, CUT:] *= 4
        for u, v in zip(forecast(a, self.m)[:2], forecast(b, self.m)[:2]):
            np.testing.assert_array_equal(u, v)

    def test_indistinguishable(self):
        a, b = twins(self.x, self.p, 0)
        np.testing.assert_array_equal(a, b)
        np.testing.assert_array_equal(evidence(a, self.m), evidence(b, self.m))

    def test_exchange(self):
        a, b = twins(self.x, self.p)
        c, d = twins(self.x, self.p, swap=True)
        np.testing.assert_array_equal(a, d)
        np.testing.assert_array_equal(b, c)

    def test_singleton(self):
        allrows = evidence(self.x, self.m)
        np.testing.assert_allclose(allrows[:1], evidence(self.x[:1], self.m), atol=1e-8)

    def test_extreme(self):
        x = np.zeros_like(self.x)
        x[0] = 8
        x[1] = -8
        self.assertTrue(np.isfinite(evidence(x, self.m)).all())


class Policy(unittest.TestCase):
    def setUp(self):
        # Todas las comprobaciones de esta fila están deliberadamente en zona favorable.
        self.a = dict(
            t=np.array([7.0]),
            admitted=np.array([False]),
            veto=np.array([False]),
            available=np.array([True]),
            rg=np.full((1, 15), 3.0),
            optical=np.full((1, 11), 10.0),
            ready=np.array([0.85]),
            sensitive=np.zeros(1),
            post=np.full((1, 3), 7.0),
            tree=np.array([[0, 0.9, 1, 0.1, 0, 1]]),
            cv=np.array([[5, 3, -2, 3, 5, 0]]),
            hit238=np.array([4.0]),
            shift238=np.array([0.1]),
            oldrisk=np.array([5.0]),
            oldlow=np.array([0.98]),
            trust=np.ones(1),
            green=np.ones(1),
            prior=np.array([5.0]),
            width=np.array([0.1]),
            low=np.array([0.95]),
            stop=np.zeros(1),
            late=np.ones(1),
        )
        self.c = np.full((1, 9), 2.0)
        self.z = np.array(
            [[7, 7, 7, 0.99, 0.98, 0.01, 0.01, 0.8, 0.99, 0.95, 0.04, 0.1]]
        )
        self.clk = np.array([[0, 0.96, 0.80, 0.15, 0]])
        self.rule = dict(
            thresholds=[3, 0.8, 1, 0.5, 0.5, 0.25], common=1, weight=1.0, extra=0
        )

    def accepts(self):
        take, when, _, _ = decide(
            self.a, self.c, self.z, self.clk, np.array([7.0]), self.rule
        )
        self.assertLessEqual(abs(when[0] - 7), 0.28)
        return bool(take[0])

    def test_reference(self):
        self.assertTrue(self.accepts())
        self.a["admitted"][:] = True
        self.z[:] = 0
        self.assertTrue(self.accepts())

    def test_disagree(self):
        self.c[0, 3] = -0.001
        self.assertFalse(self.accepts())

    def test_uncertain(self):
        self.z[0, 4] = 0.3
        self.assertFalse(self.accepts())

    def test_prior_veto(self):
        self.a["veto"][:] = True
        self.assertFalse(self.accepts())

    def test_plateau(self):
        self.a["ready"][:] = 0.45
        self.assertFalse(self.accepts())

    def test_outcome(self):
        row = {"T": 7.0, "start": 1, "256": dict(at=8, onset=1, t90=6.5)}
        self.assertEqual(compare(row, "256"), (0.5, False))
        res = report(
            [dict(row, seed=1, key="a"), dict(row, seed=1, key="b", **{"256": None})],
            "256",
        )
        self.assertEqual((res["hit"], res["coverage"], res["hands"]), (0, 0.5, 1))
        self.assertTrue(compare(dict(row, T=7.001), "256")[1])
        self.assertTrue(compare(dict(row, T=None), "256")[1])


if __name__ == "__main__":
    unittest.main()
