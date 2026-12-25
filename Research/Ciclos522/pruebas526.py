import unittest
import numpy as np
import torch
from rutas526 import HERE
from politica526 import classify, support
from controles523 import probe, rotate
from inferir525 import predict
from datos512 import feature
from train525 import spatial
from zonas516 import predict as zone
from pruebasZonas516 import example


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.x = np.stack([example(t) for t in [5, 7.8, 8, 8.1, 8.5]]).astype("f")

    def test_prefix(self):
        a = self.x.copy()
        a[:, 16:] = np.random.default_rng(526).normal(size=a[:, 16:].shape)
        for x, y in zip(predict(self.x), predict(a), strict=True):
            for k in ("point", "late", "before", "weights", "trust"):
                np.testing.assert_allclose(x[k], y[k], atol=1e-6, rtol=0)
            for k in x["curve"]:
                self.assertAlmostEqual(x["curve"][k][0], y["curve"][k][0], places=6)

    def test_common(self):
        shifted = self.x.copy()
        shifted[:, :, 248:364].reshape(5, 19, 29, 4)[..., 0:3] += np.linspace(
            0.0, 0.08, 19, dtype="f"
        )[None, :, None, None]
        a, b = [spatial(torch.from_numpy(feature(t)))[0] for t in (self.x, shifted)]
        torch.testing.assert_close(a, b, atol=1e-5, rtol=0)

    def test_ablation(self):
        v = self.x.copy()
        v[:, :, 248:348] = np.random.default_rng(522).normal(
            size=v[:, :, 248:348].shape
        )
        a = probe(v)[0]
        for r, t in zip(predict(v), a[0], strict=True):
            self.assertAlmostEqual((r["arms"][1][3] + r["arms"][3][3]) / 2, t, places=4)
        for j in range(4):
            v = rotate(v)
        b = probe(v)[0]
        np.testing.assert_array_equal(a, b)

    def test_insufficient(self):
        r = zone(self.x[0])
        self.assertEqual(support(r, dict(trust=[0] * 25, weights=[1 / 25] * 25)), 0)
        self.assertEqual(classify({"496": None, "valid": 0})[0], None)
        for a in (-1, 1):
            q = dict(t=None if a == 1 else 7, side=a)
            self.assertEqual(classify({"496": q})[0], q)

    def test_hidden(self):
        from lector526 import interpret
        from evaluar526 import read

        if not (HERE / "Entradas526.npz").exists():
            self.skipTest("sin archivo de réplica")
        meta, rr, xx = read()
        for i in range(0, len(rr), 81):
            r = rr[i]
            x = None if "reject" in r else xx[i]
            a = interpret(r, x)
            b = interpret(dict(r, T=0, seed="oculto", case="nula", crf=-1), x)
            self.assertEqual(a["526"], b["526"])
            self.assertEqual(a["reason526"], b["reason526"])


if __name__ == "__main__":
    unittest.main()
