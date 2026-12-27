"""Integridad de las mediciones históricas antes de incorporar un candidato."""

import csv
import json
import unittest
from collections import Counter

import numpy as np

from banco596 import HERE, WORK

NAMES = {
    "cuadros": "Swift 1080p",
    "retoB": "Réplica sombras y reflejos",
    "solapeB": "Réplica brillo solapado",
    "nuevo": "Habitual",
    "adverso": "Iluminación difícil",
    "reto": "Sombras y reflejos",
    "solape": "Brillo solapado",
}


class Historico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((WORK / "historico.json").read_bytes())
        with np.load(WORK / "historico.npz", allow_pickle=False) as f:
            cls.arrays = dict(f)
        cls.y = np.array([r["verdad"] or 0.0 for r in cls.rows])
        cls.late = np.array([r["caso"] == "pendiente" for r in cls.rows])

    def test_contrato(self):
        self.assertEqual(len(self.rows), 15992)
        self.assertEqual(len({r["id"] for r in self.rows}), 15992)
        self.assertEqual(set(self.arrays), {"x", "c582", "c588b", "c594"})
        x = self.arrays["x"]
        self.assertEqual(x.shape, (15992, 101, 32))
        self.assertEqual(x.dtype, np.float32)
        self.assertTrue(np.isfinite(x).all())
        self.assertEqual(int(np.sum(self.y > 0)), 2096)
        self.assertEqual(int(self.late.sum()), 2032)
        blank = ~x.any((1, 2))
        self.assertEqual(
            Counter(r["banco"] for r, b in zip(self.rows, blank, strict=True) if b),
            {"cuadros": 10},
        )
        for model, v in self.arrays.items():
            if model == "x":
                continue
            self.assertEqual(v.shape, (len(x),))
            self.assertTrue(np.isnan(v[blank]).all())
            self.assertTrue((np.isnan(v) | ((v > 0) & (v <= 8))).all())

    def test_clones_pasivos(self):
        original = {}
        n = 0
        for i, r in enumerate(self.rows):
            name = r["banco"]
            if name == "cuadros":
                continue
            if name in ("nuevo", "adverso") and r["caso"] in ("detenida", "pendiente"):
                continue
            tag = name, r["grupo"]
            j = original.setdefault(tag, i)
            if j != i:
                n += 1
                self.assertTrue(
                    np.array_equal(self.arrays["x"][i], self.arrays["x"][j])
                )
                for model in ("c582", "c594"):
                    a, b = self.arrays[model][[i, j]]
                    self.assertTrue((np.isnan(a) and np.isnan(b)) or abs(a - b) < 1e-5)
        self.assertEqual(n, 15992 - 328 - 3 * 1280 - 2 * (240 + 120))

    def test_equivalencia(self):
        path = HERE.parent / "ModeloActual/Comparacion588B.csv"
        with path.open(encoding="utf-8-sig") as f:
            data = list(csv.reader(f))[1:]
        base = np.isfinite(self.arrays["c582"])
        for name, title in NAMES.items():
            group = np.array([r["banco"] == name for r in self.rows])
            reach = group & (self.y > 0)
            controls = group & ~reach & ~self.late
            late = group & self.late
            for model in ("c582", "c588b", "c594"):
                row = next(
                    v for v in data if v[0] == title and v[1] == model[1:].upper()
                )
                t = self.arrays[model]
                take = np.isfinite(t)
                ok = reach & take & (abs(t - self.y) < 0.5)
                slow = reach & (self.y >= 6)
                masks = (
                    reach,
                    reach & take,
                    ok,
                    ok & slow,
                    slow,
                    controls,
                    controls & take,
                    controls & take & ~base,
                    late,
                    late & take,
                    late & take & ~base,
                )
                self.assertEqual(
                    [int(m.sum()) for m in masks],
                    [int(v) for v in row[3:8] + row[9:]],
                    (name, model),
                )
                valid = take & reach
                if valid.any():
                    self.assertAlmostEqual(
                        abs(t[valid] - self.y[valid]).mean(),
                        float(row[8]),
                        delta=0.0001,
                    )


if __name__ == "__main__":
    unittest.main()
