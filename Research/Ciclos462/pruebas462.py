"""Contratos para centro, movimiento local, oclusión y maduración diferida."""

import json
import unittest
from unittest.mock import patch
import cv2 as cv
import numpy as np
from centro462 import registration, extract, predict
from rastreo459 import SLOTS, INNER, K
from mapas462 import WORK, keys


class Centro462(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv.setNumThreads(1)

    def test_afin(self):
        # Ensayo con rotación local y escala cambiante conocida.
        xy = np.zeros((39, 2), "f")
        xy[0] = [72, 128]
        angles = np.linspace(0, 0.4, len(SLOTS))
        scale = np.linspace(0.93, 1.2, len(SLOTS))
        a, b = scale * np.cos(angles), scale * np.sin(angles)
        mats = np.stack([a, b, -b, a], 1).reshape(-1, 2, 2)
        c = xy[0] + np.column_stack([a, b]) * 4
        offset = np.array([3.0, -1.0])
        xy[SLOTS] = c + offset @ mats
        xy[SLOTS[:4]] += np.array([18, -8])
        defs = [
            dict(xy=pos + INNER @ m, valid=np.ones(K, bool), confidence=np.ones(K))
            for pos, m in zip(c, mats, strict=True)
        ]

        def read():
            with patch("rastreo459.register", side_effect=defs):
                return registration(np.zeros((256, 144), "u1"), [None] * len(SLOTS), xy)

        metrics, s = read()
        wanted = offset / (1 + offset @ offset / 25)
        self.assertTrue(np.allclose(s["centers"], c + wanted @ mats, atol=1e-4))
        self.assertTrue(np.allclose(s["anchor"], xy[0] + wanted, atol=1e-4))
        self.assertLess(metrics["scatter"], 1e-4)
        self.assertGreater(metrics["drift"], 10)
        self.assertLessEqual(metrics["correction"], 2.5)
        for row in defs[:-3]:
            row["valid"][0] = False
        metrics, s = read()
        self.assertIsNone(s)
        self.assertIsNone(metrics["score"])

    def test_vacio(self):
        empty = np.zeros((256, 144), "u1")
        s, samples = registration(
            empty, [empty] * len(SLOTS), np.tile([67.0, 106.0], (39, 1))
        )
        self.assertIsNone(s["score"])
        self.assertIsNone(samples)
        self.assertIsNone(predict(None, {"reject": "no"})["rest"]["score"])
        self.assertIsNone(extract(None, dict(center=np.zeros((28, 2)), start=3))[1])

    def test_paridad(self):
        f = WORK / "centro460desarrollo.json"
        if not f.is_file():
            self.skipTest("falta el mapa de desarrollo")
        file, key = keys("460", "desarrollo")[0]
        path = file / "clips" / (key + ".mp4")
        a = json.loads(f.read_text())[key]
        b = predict(path)

        def check(x, y):
            if isinstance(x, dict):
                self.assertEqual(set(x), set(y))
                for k in x:
                    check(x[k], y[k])
            elif isinstance(x, list):
                for u, v in zip(x, y, strict=True):
                    check(u, v)
            elif isinstance(x, float):
                self.assertAlmostEqual(x, y, delta=1.0e-5)
            else:
                self.assertEqual(x, y)

        check(a, b)


if __name__ == "__main__":
    unittest.main()
