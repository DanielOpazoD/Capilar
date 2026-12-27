"""Pruebas de contratos sobre filas de desarrollo y casos construidos."""

import unittest
import numpy as np
from metricas263 import ROOT, compare, strata
from regiones259 import reconstruct
from proyeccion260 import extract
from regla262 import decide
from lector262 import show
from cambio260 import cross


class Signal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x = np.random.default_rng(262).normal(0, 0.07, (10, 38, 92)).astype("f")
        cls.m = dict(np.load(ROOT / "Regiones259.npz"))
        cls.p = dict(np.load(ROOT / "Eje260.npz"))

    def test_no_pair_required(self):
        for a, b in zip(reconstruct(self.x, self.m), reconstruct(self.x[:1], self.m)):
            np.testing.assert_allclose(a[:1], b, atol=1e-7)
        np.testing.assert_allclose(
            extract(self.x, self.p)[:1], extract(self.x[:1], self.p), atol=1e-7
        )

    def test_separate(self):
        for cells, j in [(slice(14, 34), 1), (slice(34, 66), 0)]:
            v = self.x.copy()
            v[:, :, cells] = 4
            for a, b in zip(reconstruct(self.x, self.m), reconstruct(v, self.m)):
                np.testing.assert_array_equal(a[:, :, j], b[:, :, j])

    def test_unity(self):
        self.assertAlmostEqual(
            float(self.p["plain"] @ self.p["corrected"]), 1, places=5
        )

    def test_monotone(self):
        u = np.maximum(0, 1 - np.arange(38) / 30)
        t = [cross(u[None, :], v)[0] for v in (0.5, 0.9)]
        self.assertTrue(0.5 < t[0] < t[1] < 9.9)

    def test_no_change(self):
        self.assertTrue(np.isnan(cross(np.ones((1, 38)), 0.9)[0]))

    def test_only_one_frame(self):
        u = np.ones((1, 38))
        u[:, 15] = -1
        self.assertTrue(np.isnan(cross(u, 0.9)[0]))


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
        z = np.array([[7, 7, 7, 0.99, 0.98, 0.01, 0.01, 0.80, 0.99, 0.95, 0.04, 0.1]])
        self.d = dict(z=z, prior=z.copy(), cv=np.zeros((1, 7)), regions=np.ones((1, 6)))
        self.q = np.array([[3.0, 2.0, 1.0, 0.01, 0.01]])
        self.rule = dict(margin=1.5, weight=0.5)

    def accepted(self):
        return decide(self.a, self.d, self.q, self.rule)[0][0]

    def test_admit(self):
        self.assertTrue(self.accepted())

    def test_observe_veto(self):
        self.a["veto"][:] = True
        self.assertFalse(self.accepted())

    def test_refute(self):
        self.a["admitted"][:] = True
        for k in ("z", "prior"):
            self.d[k][:, 3] = 0.20
            self.d[k][:, 6] = 0.70
        self.q[0, 0] = -0.2
        self.assertTrue(self.accepted())
        self.d["regions"][:] = -1
        self.a["rg"][:, 5] = -1
        self.assertFalse(self.accepted())

    def test_only_one_region(self):
        for j in (0, 3):
            self.d["regions"][:] = 1
            self.d["regions"][:, j] = 0
            self.assertFalse(self.accepted())

    def test_abort_disagreement(self):
        self.q[0, 3] = 0.8
        self.assertFalse(self.accepted())

    def test_early(self):
        r = {"T": 7.0, "start": 3.0, "262": dict(t90=7.0, onset=0.0, at=9.9)}
        self.assertTrue(compare(r, "262")[1])

    def test_control(self):
        r = {"T": None, "start": 2.0, "262": dict(t90=6.9, onset=2.0, at=11.9)}
        self.assertTrue(compare(r, "262")[1])

    def test_boundaries(self):
        self.assertEqual(show({"262": dict(t90=8.5)}), "≥8 s")
        self.assertIn("Sin cifra", show({"262": None, "via": "refutación"}))
        self.assertEqual(
            len(strata([dict(T=6.0, contrast=None, bank="estres")])["t2"]), 1
        )


if __name__ == "__main__":
    unittest.main()
