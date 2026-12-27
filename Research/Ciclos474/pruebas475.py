"""Controles analíticos sintéticos y de pérdida de observabilidad."""

import json
import unittest
import numpy as np
from oculto475 import TIMES, predict


def movie(d, uniform=False, shift=0.0):
    areas = []
    for i in range(10):
        a = 10 if uniform else 6 + i
        y = d / d[0] + np.where(TIMES >= 8.5, shift / a, 0.0)
        areas.append(dict(id=i, curve=y.tolist(), weight=0.1, strength=a))
    return dict(score=1, zones=areas, times=TIMES.tolist())


class Pruebas(unittest.TestCase):
    def test_normal(self):
        y = 10 ** (-TIMES / 6)
        p = predict(movie(y))
        self.assertAlmostEqual(p["time"], 6, delta=0.3)
        self.assertLess(p["late"], 0.05)
        self.assertLess(p["low"], p["high"])
        self.assertLessEqual(p["gainLow"], 1 / y[0] + 1e-6)
        self.assertGreaterEqual(p["gainHigh"], 1 / y[0] - 1e-6)
        self.assertAlmostEqual(p["hidden"], 1 - 1 / p["gain"])
        self.assertAlmostEqual(p["initial"], 10.5 * p["gain"])
        self.assertGreater(p["initial"], 10.5)

    def test_largo(self):
        d = 1 / (1 + 9 * (TIMES / 8.4) ** 2.4)
        p = predict(movie(d))
        self.assertGreater(p["late"], 0.9)
        self.assertAlmostEqual(p["time"], 8.4, delta=0.25)

    def test_parada(self):
        for t in [3.0, 6.0, 8.0, 8.5]:
            for ceiling in [0.11, 0.105]:
                y = np.maximum(10 ** (-TIMES / t), ceiling)
                p = predict(movie(y))
                self.assertIsNone(p["time"])
                self.assertIsNotNone(p["forecast"])

    def test_gradiente(self):
        y = 10 ** (-TIMES / 6)
        p = predict(movie(y, shift=0.8))
        # La anchura de la compresión varía, pero la deriva es común.
        self.assertAlmostEqual(p["tailGradient"] * p["gain"], y[-2] / y[0])
        self.assertAlmostEqual(p["tailSpread"], 0.0)
        self.assertGreater(p["disagreement"], 0.04)
        self.assertIsNone(predict(movie(y, uniform=True))["tailGradient"])

    def test_cola(self):
        y = 10 ** (-TIMES / 7.0)
        a = predict(movie(y))
        y[TIMES > 7] = 0.15
        b = predict(movie(y))
        self.assertEqual(a["prefixEvent"], b["prefixEvent"])
        self.assertGreater(a["event"], b["event"])
        self.assertIsNone(b["time"])

    def test_oculta(self):
        y = 10 ** (-TIMES / 7.0)
        for at in [[0], [-1, -2, -3]]:
            s = movie(y)
            for z in s["zones"]:
                for i in at:
                    z["curve"][i] = None
            self.assertIsNone(predict(s)["time"])

    def test_sin_datos(self):
        s = movie(10 ** (-TIMES / 7.0))
        for x in [
            None,
            {},
            dict(s, score=float("nan")),
            dict(s, times=[0.5]),
            dict(s, zones=s["zones"][:2]),
            dict(s, zones=[s["zones"][0]] * 10),
        ]:
            p = predict(x)
            self.assertIsNone(p["time"])
            json.dumps(p, allow_nan=False)

    def test_ignora_verdad(self):
        s = movie(10 ** (-TIMES / 6.0))
        self.assertEqual(
            predict(s),
            predict(dict(s, T=8.7, crf=0, glove=True, key="invento", latent="x")),
        )


if __name__ == "__main__":
    unittest.main()
