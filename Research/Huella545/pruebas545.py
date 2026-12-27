import unittest
import numpy as np
from extraer545 import HERE
from gradiente545 import experiment
from huella545 import raster, support
from malla545 import C25, C81, A25, UV, GRID
from relojes545 import Signals
from proyeccion545 import projector
from confirmar545 import summary


class Test545(unittest.TestCase):
    def test_mesh(self):
        np.testing.assert_allclose(UV[C25], GRID[:25], atol=1e-6)
        for k in [C25, C81, A25]:
            self.assertEqual(len(set(k)), len(k))
            self.assertIn(84, k)
        self.assertEqual(set(C25) & set(C81), set(C25))
        self.assertEqual(len(C25), len(A25))

    def test_projection(self):
        for name in ["C81", "huella"]:
            for p in [np.zeros((169, 2)), np.ones((169, 2))]:
                w, good = projector(name, p)
                np.testing.assert_allclose(w.sum(1), 1, atol=1e-6)
                if name == "huella" and not p.any():
                    self.assertFalse(good.any())
                else:
                    self.assertTrue(good.all())
        self.assertFalse(support("huella", np.zeros((169, 2))).any())

    def test_half_change(self):
        e = experiment()
        self.assertEqual(e["sin_cambio"]["original"]["n"], 0)
        self.assertLess(e["hacia_dentro"]["original"]["quantiles"][2], 0)
        self.assertGreater(e["hacia_fuera"]["original"]["quantiles"][0], 0)
        for k in ("hacia_fuera", "hacia_dentro", "uniforme"):
            a, _, b = e[k]["permuted"]["quantiles"]
            self.assertLess(a, 0)
            self.assertGreater(b, 0)

    def test_union(self):
        m = np.zeros((192, 108), int)
        a = raster(m, np.array([[50, 72]]), 18)
        b = raster(m, np.array([[50, 72], [50, 72]]), 18)
        np.testing.assert_equal(a, b)
        self.assertEqual(a[2], 1)
        self.assertEqual(raster(m, np.empty((0, 2)), 12)[-1], 0)

    def test_split(self):
        seen = set()
        root = HERE / "matrices"
        for part, size in [
            ("fit", 144),
            ("cal", 160),
            ("test", 96),
            ("replica/test", 64),
        ]:
            z = Signals(root / (part + ".npz"))
            self.assertEqual(len(z.ids), size)
            self.assertFalse(seen & z.ids)
            seen.update(z.ids)
            for a in z.d.values():
                self.assertTrue(np.isfinite(a).all())

    def test_accounting(self):
        for folder in (HERE / "matrices", HERE / "matrices/replica"):
            d, _, _ = summary(folder)
            self.assertEqual(d["n"], d["visible"] + d["controls"] + d["censored"])
            for k in ["C25", "C81", "huella"]:
                r = d[k]
                self.assertEqual(
                    r["correct"], d["C25"]["correct"] + r["gained"] - r["lost"]
                )
                self.assertEqual(
                    r["reported"], r["fp"] + r["early"] + r["visibleReported"]
                )
