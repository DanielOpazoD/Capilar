"""Pruebas de aislamiento del reloj y su diagnóstico de desarrollo."""

import json
import unittest

import numpy as np

import reloj435 as r


class Reloj(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(435).uniform(0.2, 0.7, (4, 38, 124))
        self.prev = [dict(zip(r.FIELDS, r.weights()["center0"])) for _ in self.x]

    def test_sin_dependencia_de_vecinos_ni_etiquetas(self):
        base = r.predict(self.x, self.prev)
        for i, result in enumerate(base):
            single = r.predict(
                self.x[i : i + 1],
                [{"conjunto": {**self.prev[i], "valid": False}, "seed": 99}],
            )
            self.assertEqual(set(result), {"time", "late", "before"})
            self.assertTrue(0 <= result["late"] <= 1)
            for k, v in result.items():
                self.assertAlmostEqual(v, single[0][k], places=10)
        self.assertEqual(r.predict(self.x[:0], []), [])

    def test_solo_senales_previstas(self):
        x = self.x.copy()
        x[:, :, :26] = 999
        x[:, 1:, 26:30] = 999
        x[:, :, 30:36] = 999
        x[:, :, 49:80] = 999
        x[:, :, 93:] = 999
        np.testing.assert_array_equal(
            r.features(x, self.prev), r.features(self.x, self.prev)
        )
        x[:, -1, 36:49] += 2
        self.assertFalse(
            np.allclose(r.features(x, self.prev), r.features(self.x, self.prev))
        )

    def test_observaciones_invalidas(self):
        with self.assertRaises(ValueError):
            r.predict(self.x[:, :-1], self.prev)
        with self.assertRaises(ValueError):
            r.predict(self.x, self.prev[:1])
        with self.assertRaises(ValueError):
            r.predict(self.x, [{**p, "p8": np.nan} for p in self.prev])
        self.x[1, 1, 36] = np.nan
        with self.assertRaises(ValueError):
            r.predict(self.x, self.prev)

    def test_rechaza_tiempos_ausentes_o_fuera_de_dominio(self):
        z = r.features(self.x, self.prev)
        for t in (0.0, np.nan, np.inf, 8.51):
            with self.assertRaises(ValueError):
                r.fit(z, np.array([t, 6.5, 7.5, 8.1]))

    def test_bancos_historicos(self):
        report = json.loads((r.HERE / "Reloj435.json").read_text())
        for bank in ("406", "412"):
            self.assertEqual(report[bank]["used"], 0)
            self.assertNotIn("435", report[bank])
        n = 0
        for bank in ("400", "418", "424", "430"):
            fold = report[bank]
            self.assertEqual(fold["training"] + fold["used"], report["n"])
            self.assertEqual(fold["435"]["all"]["n"], fold["used"])
            self.assertLess(fold["hands"], report["hands"])
            n += fold["used"]
        self.assertEqual(n, report["n"])
        self.assertEqual(n, report["pooled"]["435"]["all"]["n"])


if __name__ == "__main__":
    unittest.main()
