import unittest
import numpy as np
from color247 import GROUPS, fields, reconstruct
from contraste248 import contrast
from coherencia249 import nested, outcomes, posterior
from lector250 import show
from regla250 import decide, allowed
from metricas251 import summary


class Checks(unittest.TestCase):
    def setUp(self):
        a = np.ones((2, 39, 150, 4), "f")
        a[:, :, :, :3] = 100
        a[:, 1:, :127, 1] += 30 * np.exp(-np.arange(38) / 9)[None, :, None]
        self.a = a

    def test_four(self):
        np.testing.assert_allclose(GROUPS.sum(1), 1, atol=1e-6)
        self.assertTrue(((GROUPS[:4] > 0).sum(0) <= 1).all())

    def test_reference(self):
        a = self.a
        a[:, 1:, :, 0] *= 0.95
        a[:, 1:, :, 1] *= 1.08
        q = contrast(a)
        self.assertTrue(np.all(q[:, 5] > 0))
        self.assertTrue(np.all(q[:, 4] == 1))

    def test_empty(self):
        self.a[:, :, :, :3] = 0
        self.assertTrue(np.isfinite(fields(self.a)[0]).all())
        self.assertTrue((contrast(self.a)[:, 4:6] == 0).all())

    def test_clipped(self):
        self.a[:, :, :, 0] = 255
        self.assertTrue((contrast(self.a)[:, 4:6] == 0).all())

    def test_shaft(self):
        q = contrast(self.a)
        self.a[:, :, 127:135, :3] = 235
        np.testing.assert_allclose(q[:, :14], contrast(self.a)[:, :14])

    def test_block(self):
        self.a[:, :, GROUPS[0] > 0, 3] = 0
        self.assertTrue((fields(self.a)[1][:, :, 0] < 4).all())

    def test_invalid(self):
        self.a[1, 1, 1, 1] = np.nan
        with self.assertRaises(ValueError):
            fields(self.a)

    def test_alignment(self):
        x = np.ones((2, 1, 2))
        model = dict(
            center=[0.0, 1.0],
            scale=[1.0, 1.0],
            coef=[[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]],
        )
        np.testing.assert_allclose(reconstruct(x, model), 3.0)

    def test_coherence(self):
        a = nested(np.random.default_rng(246).normal(0, 20, (10000, 6)))
        self.assertTrue((a[:, 0] >= a[:, 1]).all())
        self.assertTrue((a[:, 0] + a[:, 2] <= 1.00000001).all())

    def test_not_terminal(self):
        y = np.zeros((4, 40))
        y[0, -1] = 0.09
        y[1, -1] = 0.04
        y[2, -5:] = 0.04
        c, s, _ = outcomes(np.array([5.0, 5.0, 6.0, np.inf]), y)
        self.assertEqual(c.tolist(), [True, True, True, False])
        self.assertEqual(s.tolist(), [False, False, True, False])

    def test_clock(self):
        d = np.zeros((2, 4, 158))
        d[:, :, 26] = 0.10
        d[:, :, 38] = 0.9
        p = posterior(d)
        np.testing.assert_allclose(p[:, 0], 6.875)
        np.testing.assert_allclose(p[:, 1], 6.875)

    def test_false_too_early(self):
        r = dict(start=2, T=7, key="early")
        r["250"] = dict(t90=6.8, onset=1, at=8.95)
        e = summary([r], "250")
        self.assertEqual([e["valid"], e["fp"]], [0, 1])

    def test_boundary(self):
        e = dict(t90=5.5, onset=0.0, at=9.9)
        r = {"250": e, "T": 6.0, "start": 0.0, "key": "sample"}
        self.assertEqual(summary([r], "250")["hit"], 0)
        self.assertEqual(show({"250": dict(t90=8.0)}), "≥8 s")
        self.assertIn("Sin cifra", show({"250": None, "via": "cruce incierto"}))

    def test_invariants(self):
        n = 6
        d = dict(
            prior=np.ones(n) * 5,
            oldrisk=np.ones(n) * 5,
            cv=np.ones((n, 6)) * 6,
            rg=np.ones((n, 15)) * 2,
            tree=np.ones((n, 6)) * 0.15,
            post=np.ones((n, 3)) * 7,
            optical=np.ones((n, 11)) * 10,
            green=np.ones(n),
            sensitive=np.zeros(n),
            trust=np.ones(n),
            hit238=np.ones(n),
            veto=np.zeros(n, bool),
            available=np.ones(n, bool),
            admitted=np.zeros(n, bool),
            t=np.ones(n) * 7,
            width=np.ones(n) * 0.1,
            oldlow=np.ones(n),
            low=np.ones(n),
            stop=np.zeros(n),
            late=np.ones(n),
            shift238=np.ones(n) * 0.2,
        )
        d["available"][0] = False
        d["veto"][1] = True
        d["admitted"][2] = True
        d["late"][3] = 0.3
        d["rg"][4, 5] = 0.2
        rule = dict(thresholds=[2.5, 0.5, 1.5, 0.5, 0.8], clock=0, weight=0, extra=2)
        a, t, add, stats = decide(d, rule)
        self.assertEqual(a.tolist(), [False, False, True, False, False, True])
        self.assertEqual(add.sum(), 1)
        self.assertEqual(t[2], 7.0)
        self.assertTrue(np.all(allowed(d, stats, 0.25) >= allowed(d, stats)))


if __name__ == "__main__":
    unittest.main()
