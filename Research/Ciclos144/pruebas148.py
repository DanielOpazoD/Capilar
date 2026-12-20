"""Pruebas de separación del pronóstico y confirmación en desarrollo."""

import unittest
from unittest.mock import patch
import numpy as np
import torch
from bancos144 import ROOT, read, source, previous, policy142, stack, votes
from referencias144 import historic
from confirmar147 import observe, decide
from lector148 import screen
from reloj147 import finish
from pesos146 import load
from pesos140 import load as earlier


class Integrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.p = read(ROOT / "r147/Politica.json")
        cls.x = np.array(np.load(source("143") / "x.npy")[:48])
        cls.x[:, :, :172] = 0

    def test_no_forecasts(self):
        a, m, *_ = screen(self.x, self.p)
        with (
            patch.object(type(load()[0]), "project", side_effect=AssertionError),
            patch.object(type(earlier()[0]), "project", side_effect=AssertionError),
        ):
            b, n, *_ = screen(self.x, self.p)
        np.testing.assert_array_equal(a, b)
        np.testing.assert_allclose(m, n, atol=1e-7)

    def test_no_clock(self):
        with patch("reloj147.cues", side_effect=AssertionError):
            e, c = finish(np.zeros(2, bool), np.zeros(2), None, None, None, None, None)
        self.assertEqual(e, [None, None])
        self.assertEqual(c, [None, None])

    def test_batches(self):
        a, m, *_ = screen(self.x, self.p)
        b, n, *_ = screen(self.x[::7], self.p)
        np.testing.assert_array_equal(a[::7], b)
        np.testing.assert_allclose(m[::7], n, atol=2e-5)

    def test_historical(self):
        from reloj141 import subset

        old, h, z = stack("old"), stack("140"), stack("146")
        o = historic()
        f = observe(z, o, h, votes(), policy142()["gate"])
        a, m = decide(f, self.p["gate"])
        self.assertFalse((a & ~old["ok"]).any())
        self.assertTrue(np.all(f["terminal"][a] <= 0.10))
        self.assertEqual(len(a), self.p["profiles"])
        self.assertTrue(np.isfinite(m).all())
        # Reproducir las decisiones y puntuaciones históricas de 142.
        idx = np.flatnonzero(old["batch"] >= 30)
        rr = []
        for tag in ["", "Deriva", "Estres"]:
            rr.extend(
                r
                for r in read(previous.ROOT / f"r143/Lecturas{tag}.json")
                if r["idx"] is not None
            )
        self.assertEqual([r["key"] for r in rr], old["ids"][idx].tolist())
        np.testing.assert_array_equal(f["earlier"][idx], [bool(r["event"]) for r in rr])
        np.testing.assert_allclose(
            f["margin142"][idx], [r["diagnostic"]["margin"] for r in rr], atol=2e-5
        )
        # Los campos ignorados incluyen todas las fechas y todos los pronósticos.
        i = np.arange(0, len(a), 97)

        def trim(data):
            return subset(
                {
                    k: v
                    for k, v in data.items()
                    if k not in ("hybrid", "exp", "neural", "weight")
                },
                i,
            )

        obs = observe(trim(z), trim(o), trim(h), votes()[i], policy142()["gate"])
        b, n = decide(obs, self.p["gate"])
        np.testing.assert_array_equal(a[i], b)
        np.testing.assert_allclose(m[i], n, atol=2e-6)


if __name__ == "__main__":
    unittest.main()
