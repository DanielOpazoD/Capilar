"""Controles unitarios independientes de la posición del ejemplo."""

import json
import unittest

import numpy as np

from banco596 import BLOCKS, WORK, capture
from calibrar598 import data
from decision598 import decide, evidence, raw
from evaluar599 import contrasts, stats
from fisica598 import optics
from nativo600 import samples


class Validacion(unittest.TestCase):
    def test_sin_fugas(self):
        groups = set()
        for name in (*BLOCKS, "piloto", "swift"):
            rows = json.loads((WORK / f"{name}.json").read_text())
            now = {r["grupo"] for r in rows}
            self.assertFalse(groups & now)
            groups |= now
        with self.assertRaises(AssertionError):
            data("externo")

    def test_ausencia(self):
        x = np.zeros((1, 101, 32))
        p = np.ones((1, 4, 13))
        f = evidence(p, optics(x))
        self.assertFalse(f["ok"][0])
        self.assertTrue(np.isnan(raw(f)[0]))
        loose = {"maximo": 100, "fisica": 0, "corte": -10, "margen": -100, "apoyo": 0}
        self.assertTrue(np.isnan(decide(f, loose)[0]))

    def test_prefijo(self):
        for *_, z, q, p in samples("piloto"):
            if np.isfinite(z).all() and np.isfinite(q).all():
                break
        x, v = capture(z, q, p)
        self.assertTrue(x.any())
        for source in (z, q):
            copy = source.copy()
            source[-2, 0] = np.nan
            x, u = capture(z, q, p)
            self.assertFalse(x.any())
            np.testing.assert_array_equal(u[:81], v[:81])
            self.assertTrue(np.isnan(u[81:]).all())
            source[0, 0] = np.nan
            self.assertTrue(np.isnan(capture(z, q, p)[1]).all())
            source[:] = copy

    def test_borde(self):
        rows = [
            {"caso": c, "verdad": d, "grupo": 0}
            for c, d in (
                ("llega", 3.0),
                ("llega", 8.0),
                ("llega", 4.0),
                ("sombra", None),
                ("pendiente", None),
            )
        ]
        a = np.array([2.5, 7.99, np.nan, 3, np.nan])
        b = np.array([3, np.nan, np.nan, np.nan, 2])
        s = stats(rows, a, b)
        self.assertEqual(
            (
                s["gana"],
                s["pierde"],
                s["llegadas"]["cifras"],
                s["llegadas"]["aciertos"],
            ),
            (1, 1, 2, 1),
        )
        self.assertEqual(
            (s["nuevos"], s["anticipaEvitada"], s["maeComun"]), (1, 1, 0.5)
        )
        comp = contrasts(rows, {"A": a, "B": b, "C": a, "D": b, "c600": a, "c594": b})
        np.testing.assert_allclose(
            comp["profesor"]["u2"], stats(rows, b, b)["u2"] - s["u2"]
        )

    def test_recuperar_swift(self):
        for name in ("piloto", "swift"):
            with np.load(WORK / f"{name}.npz") as a:
                x, prev = a["x"], a["prior"]
            for i, (*_, z, q, p) in enumerate(samples(name)):
                if np.isfinite(z).all() and np.isfinite(q).all():
                    continue
                y, base = capture(z, q, p)
                np.testing.assert_array_equal(y, x[i])
                np.testing.assert_array_equal(base, prev[i])
