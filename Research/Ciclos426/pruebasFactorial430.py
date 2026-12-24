"""Los promedios y las diferencias se comprueban sin necesidad de conocer el examen."""

import unittest

import numpy as np

from factorial430 import ARMS, METRICS, contrast, hand


def scene():
    rows = []
    for family in ["doble", "hill"]:
        for light in ["estable", "descenso"]:
            for case in ["llega", "detenida"]:
                for code in ["18", "28"]:
                    r = {
                        "family": family,
                        "light": light,
                        "motion": "0",
                        "case": case,
                        "crf": code,
                        "valid": "1",
                        "stats": {},
                    }
                    for k in ARMS:
                        r[k + "_event"] = 1.0 if case == "llega" else 0.0
                        r["stats"][k] = {"useful": int(case == "llega")}
                    rows.append(r)
    return rows


class Factorial(unittest.TestCase):
    def test_perfect(self):
        q = hand(scene())
        np.testing.assert_allclose(q, np.tile([0, 1, 0, 1, 0, 0, 0, 0, 1], (4, 1)))
        for val in contrast(q).values():
            np.testing.assert_array_equal(val, np.zeros(len(METRICS)))

    def test_loss(self):
        rr = scene()
        for r in rr:
            for k in ("base426", "frontera"):
                if r["crf"] == "28":
                    r[k + "_event"] = 0.75
        out = contrast(hand(rr))
        self.assertAlmostEqual(out["compresion"][4], -0.5)
        self.assertAlmostEqual(out["compresion"][1], 0.25)
        self.assertAlmostEqual(out["compresion"][2], -0.5)
        self.assertAlmostEqual(out["compresion"][3], 0.5)
        np.testing.assert_allclose(out["interaccion"], 0.0)

    def test_missing(self):
        with self.assertRaises(AssertionError):
            hand(scene()[:-1])
