"""Controles ejecutables. Solo se necesita la tabla local, el código y NumPy."""

import csv
import json
import unittest

import numpy as np

from meseta551 import FPS, HERE, H, first, relative, stable, summarize


class Meseta(unittest.TestCase):
    def test_sin_respuesta(self):
        y = np.zeros(H + 1)
        self.assertIsNone(relative(y, H))
        self.assertIsNone(stable(y[:, None], np.ones(1), FPS, True))

    def test_ganancia(self):
        y = 1 - 10.0 ** (-np.arange(H + 1) / (3 * FPS))
        self.assertEqual(first(0.88 * y, 0.792), 3 * FPS)
        self.assertIsNone(first(y * 0.88, 0.90))
        self.assertEqual(relative(0.88 * y, H), relative(y, H))
        fixed = np.minimum(y, 0.88)
        self.assertEqual(first(fixed, 0.88), 83)
        self.assertEqual(first(fixed, 0.792), 62)
        self.assertIsNone(first(fixed, 0.90))

    def test_misma_historia(self):
        common = np.r_[np.linspace(0, 0.88, FPS + 1), np.full(FPS, 0.88)]
        fixed = np.r_[common, np.full(FPS, 0.88)]
        pause = np.r_[common, np.linspace(0.89, 1, FPS)]
        for y in [fixed, pause]:
            self.assertEqual(stable(y[:, None], np.ones(1), FPS, True), 2 * FPS)
        self.assertIsNone(first(fixed, 0.9))
        self.assertGreater(first(pause, 0.9), 2 * FPS)

    def test_promedio_oculta_movimiento(self):
        z = np.column_stack([np.ones(FPS + 1), np.linspace(0.90, 1, FPS + 1)])
        w = np.array([0.85, 0.15])
        self.assertEqual(stable(z, w, FPS, False), FPS)
        self.assertIsNone(stable(z, w, FPS, True))

    def test_tabla(self):
        with (HERE / "Curvas551.csv").open() as f:
            rows = [
                {
                    k: (v if k == "panel" else float(v) if k == "tope" else int(v))
                    for k, v in r.items()
                    if v
                }
                for r in csv.DictReader(f)
            ]
        stats = json.loads((HERE / "Resultados551.json").read_text())
        self.assertEqual(len({r["mano"] for r in rows}), 192)
        for name, wanted in stats.items():
            group = (
                ("examen", "replica")
                if name == "ordinario"
                else ("ondas" if name == "limite" else name,)
            )
            sub = [r for r in rows if r["panel"] in group]
            self.assertEqual(summarize(sub), wanted)
        self.assertTrue(all(r["t90_tope"] <= r["inicio_tope"] for r in rows))
        for r in rows:
            if "llega_30_zonas" in r:
                self.assertLessEqual(r["llega_30_zonas"], H)


if __name__ == "__main__":
    unittest.main()
