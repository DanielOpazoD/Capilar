"""Propiedades de la calibración histórica, de los conjuntos y de sus intervalos."""

import unittest, json
import numpy as np
from rutas496 import HERE
from incertidumbre495 import load, fit, order, predict, probabilities, LABELS
from evidencia495 import hashes


class Incertidumbre(unittest.TestCase):
    def test_fuente(self):
        cal = load()
        self.assertEqual(cal["hashes"], hashes())
        self.assertEqual((len(cal["fit"]), len(cal["calibrate"])), (48, 64))
        old = json.loads((HERE / "nube/matrices.json").read_text())["seeds"]
        old = set(old["entrena"] + old["verifica"])
        self.assertFalse(old & set(cal["fit"] + cal["calibrate"]))
        self.assertFalse(set(cal["fit"]) & set(cal["calibrate"]))
        self.assertLess(max(cal["fit"] + cal["calibrate"]), 31045001)
        self.assertEqual(cal["classN"], [64, 32, 32])

    def test_rechaza_otra_serie(self):
        with self.assertRaises(ValueError):
            fit([dict(seed=31046001, tag="examen")])

    def test_orden(self):
        self.assertEqual(order([i for i in range(1, 65)], 0.80), 52)
        self.assertEqual(order([i for i in range(1, 33)], 0.90), 30)
        with self.assertRaises(ValueError):
            order([], 0.8)
        with self.assertRaises(ValueError):
            order([1], 0.9)

    def test_sin_origen(self):
        r = predict(dict(valid=False))
        self.assertIsNone(r["late"])
        self.assertEqual(set(r["options"]), set(LABELS))
        self.assertIsNone(r["high"])

    def test_logit_acotado(self):
        for x in [0.0, 0.45, 1.0]:
            n = dict(
                event=x,
                late=x,
                at8=[x] * 4,
                last=[x] * 4,
                stop=1.0 - x,
                point=7.0,
                advance=0.01,
                q10=5.0,
                q90=9.75,
            )
            r = dict(valid=True, dual=n, clock=n, boundary=n)
            e, l, p = probabilities(r, load())
            self.assertAlmostEqual(sum(p), 1.0)
            self.assertTrue(np.isfinite([e, l, *p]).all())
            self.assertTrue(min(p) >= 0.0)
            v = predict(r)
            self.assertTrue(0 <= v["low"] < v["high"] <= 10)
            self.assertEqual(v, predict(dict(r, T=2.7, seed=123, glove=True, crf=28)))
