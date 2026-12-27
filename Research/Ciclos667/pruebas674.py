import csv
import json
import unittest

import numpy as np
import torch
from lector665 import analyze as original
from pruebas_selector607 import CAMERA

from arbol674 import correct
from factorial667 import render
from inferir674 import HERE, predict, setup
from lector674 import adjust, analyze
from reserva674 import assemble


class Revision674(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.model = setup()

    def test_ledger(self):
        with (HERE / "Balance674.csv").open() as f:
            rows = list(csv.DictReader(f))
        a, b = rows[:2]
        self.assertEqual(
            int(b["aciertos"]) - int(a["aciertos"]),
            int(b["ganados"]) - int(b["perdidos"]),
        )
        self.assertGreaterEqual(int(b["aciertosLentos"]), int(a["aciertosLentos"]))
        self.assertLess(float(b["p975"]), 0)
        self.assertLessEqual(float(b["mae"]) - float(a["mae"]), -0.005)
        for a, b in zip(rows[::2], rows[1::2], strict=True):
            for k in ["grupo", "familias", "llegadas", "cifras", "fp", "anticipadas"]:
                self.assertEqual(a[k], b[k])
            self.assertEqual(int(b["fpNuevos"]) + int(b["anticipadasNuevas"]), 0)

    def test_adjustment(self):
        z, q, pos, *_ = render(2, 18000000, held=True)
        x = [v.numpy() for v in (z, q, pos)]
        old = np.linspace(0.02, 8, len(z))
        old[::3] = np.nan
        b = predict(self.model, *x, old)
        np.testing.assert_equal(np.isnan(old), np.isnan(b))
        self.assertTrue(np.nanmax(abs(old - b)) <= 0.250001)
        for i in [1, 4, 8]:
            self.assertAlmostEqual(b[i], adjust(old[i], *(v[i] for v in x)), delta=1e-5)
        self.assertIsNone(adjust(None, None, None, None))

    def test_missing(self):
        vals = np.array([0.01, 1, 8, np.nan])
        p = np.zeros((4, 3, 2))
        p[1] = np.nan
        data = correct(vals, p, *self.model[1:])
        self.assertEqual(data[1], 1.0)
        self.assertTrue(np.isnan(data[3]))
        self.assertTrue(0 < data[0] and data[2] <= 8)

    def test_legacy(self):
        doc = json.loads(CAMERA.read_bytes())
        a, b = original(doc, 4000000, "663C"), analyze(doc, 4000000)
        self.assertEqual(a["T90_s"], b["T90_663C_s"])
        self.assertAlmostEqual(b["T90_s"] - b["correccion_s"], a["T90_s"])
        self.assertEqual(a["relojes"], b["relojes"])
        r = analyze(doc, 100)
        self.assertIsNone(r["T90_s"])
        self.assertIsNone(r["T90_663C_s"])

    def test_complement(self):
        for key, n in [("borde", 4), ("factorial", 8), ("mixto", 24)]:
            main = assemble(key, 17200000)
            extra = assemble(key, 17200000, True)
            _, count = np.unique(np.r_[main[-1], extra[-1]], return_counts=True)
            np.testing.assert_equal(count, np.full(32, n))
            self.assertFalse((extra[3] <= 8).any())
