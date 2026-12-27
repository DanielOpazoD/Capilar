"""Tests de límites, controles y equivalencia del lector."""

import unittest
import torch
import numpy as np
from anatomia222 import analyze
from lector226 import display, augment
from metricas227 import report
from optica225 import physical, timing, decide
from inferir223 import infer
from sello226 import verify


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        verify()

    def test_boundaries(self):
        self.assertEqual(display({"226": {"t90": 8.0}}, "226"), "≥8 s")
        self.assertTrue(display({"226": None}, "226").startswith("Sin cifra"))
        rows = [
            dict(key=i, seed=i, start=1, T=t, x=dict(onset=1, at=3, t90=1.5))
            for i, t in enumerate([None, 2.1, 2, 1.99])
        ]
        z = report(rows, "x")
        self.assertEqual((z["valid"], z["hit"], z["fp"]), (2, 1, 2))

    def test_timing(self):
        v = np.array([1.0, 7.5])
        z = timing(
            dict(oldtime=v, when=v[::-1]),
            v,
            dict(w=1.0, prev=0.0, correction=0.0),
            np.zeros(2),
        )
        np.testing.assert_allclose(z - v, [0.18, -0.18])

    def test_static(self):
        frames = np.ones((75, 80, 48, 3), "u1") * 100
        self.assertFalse(analyze(np.arange(75) / 30, frames)["accepted"])
        self.assertFalse(analyze(np.arange(6) / 30, frames[:6])["accepted"])

    def test_raw(self):
        x = np.zeros((3, 38, 92), "f")
        x[1, :, 1] = 0.1
        x[2, :, 8] = 0.1
        a = physical(x)
        self.assertTrue(np.isfinite(a).all())
        self.assertFalse(np.array_equal(a[1], a[2]))

    def test_optical_veto(self):
        a = dict(
            oldscore=np.full((2, 4), 6.0),
            older=np.full((2, 3), 6.0),
            low=np.ones(2) * 4,
            risk=np.zeros(2),
            delay=np.zeros(2),
            precision=np.ones(2),
        )
        u = np.full((2, 4), 5.0)
        u[1, 3] = -2.0
        r = dict(bound=3.0, low=1.0, delta=0.4, hit=1.0, raw=0.0, veto=0.0)
        for b in [True, False]:
            np.testing.assert_array_equal(decide(a, np.full(2, b), u, r), [True, False])

    def test_network(self):
        x = np.random.default_rng(226).normal(0, 0.15, (2, 38, 92)).astype("f")
        n = infer(x)
        np.testing.assert_allclose(n[0], infer(x[:1])[0], atol=2e-5)
        self.assertRaises(ValueError, infer, x[:, :37])
        x[0, 0, 0] = np.nan
        self.assertRaises(ValueError, infer, x)

    def test_geometry(self):
        row = {
            "214": {},
            "proposal214": 3.0,
            "dates": [3.0] * 4,
            "score214": [5.0] * 4,
            "confidence": [5.0] * 3,
            "proposal": 3.0,
        }
        q = augment([row], np.zeros((1, 38, 92), "f"), [False], [1.0])[0]
        self.assertIsNone(q["226"])
        self.assertEqual(q["route226"], "geometría")


if __name__ == "__main__":
    unittest.main()
