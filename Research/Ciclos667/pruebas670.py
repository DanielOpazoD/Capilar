"""Controles de fase, reloj, abstención y aislamiento de las familias."""

import csv
import unittest
from pathlib import Path

import numpy as np

import luz670 as luz


class LuzUnica(unittest.TestCase):
    def test_no_interpolacion_a_traves_de_la_presion(self):
        x = np.zeros((1, 121, 1, 1))
        x[:, 20:] = 1
        y = luz.interpolate6(x)
        np.testing.assert_array_equal(
            y[:, :, 1:5], np.broadcast_to(x[:, :, None], y[:, :, 1:5].shape)
        )

    def test_energia_y_fase(self):
        np.testing.assert_array_equal(luz.duty(0)[0], [0, 0, 1, 1, 0, 0])
        np.testing.assert_array_equal(luz.duty(1)[0], [0, 0, 0, 1, 1, 0])
        np.testing.assert_allclose(luz.duty(np.linspace(0, 2, 121)).sum(axis=1), 2)
        with self.assertRaises(ValueError):
            luz.duty(2.001)

    def test_demodulacion_sin_reloj_externo(self):
        # Recuperación exponencial con T90 exacto y campo ambiente inclinado.
        def clip(seconds, delay):
            change = np.zeros(121)
            change[20:] = np.exp(-np.log(10) * np.arange(101) / (10 * seconds))
            light = np.full((121, 21, 3), 50.0)
            light[:, :13, 1] *= np.exp(0.05 * change[:, None])
            ambient = (
                80
                + 2 * luz.SLOTS[None, :, None, None]
                + np.cos(np.arange(121))[:, None, None, None]
            )
            return ambient + luz.duty(delay)[:, :, None, None] * light[:, None]

        phases = np.linspace(0, 1.2, 121)
        a = luz.recover(clip(6, 0))
        b = luz.recover(clip(6, phases))
        np.testing.assert_allclose(a, b, atol=1e-12)
        self.assertAlmostEqual(luz.clock(b, True)[0], 6, delta=0.1)
        self.assertTrue(np.isnan(luz.clock(luz.recover(clip(8.5, phases)), True)[0]))

    def test_sin_pulso_o_sin_contraste(self):
        x = np.full((121, 6, 21, 3), 100.0)
        self.assertIsNone(luz.recover(x))
        self.assertTrue(np.isnan(luz.clock(None, True)[0]))
        self.assertTrue(np.isnan(luz.clock(np.zeros((121, 13, 3)), True)[0]))
        x[0, 1, 0, 2] = np.nan
        with self.assertRaises(ValueError):
            luz.recover(x)
        with self.assertRaises(ValueError):
            luz.recover(x[:120])

    def test_compensacion_total(self):
        rows = luz.generate(("596", luz.FIRST + 70_000))
        for method in luz.METHODS:
            values = np.array(
                [r[6:] for r in rows if r[2] == "comun" and r[5] == method]
            )
            np.testing.assert_array_equal(values, np.broadcast_to(values[:1], (3, 3)))
        with self.assertRaises(ValueError):
            luz.calibrate(rows)

    def test_umbrales_excluyen_deslizamiento_y_copia(self):
        rows = [
            ("590", 0, name, "mixta", 3, "anillo_reposo", 3, 0.08, score)
            for name, score in zip(
                ("movil", "mitad", "deslizamiento", "comun"),
                (0.1, 0.2, 0.3, 0.5),
                strict=True,
            )
        ]
        cuts = luz.calibrate(rows)
        self.assertEqual(cuts["independiente"], 0.1)
        self.assertEqual(cuts["mixta"], 0.2)

    def test_pareo(self):
        pair = luz.paired({1, 2, 4}, {3, 4}, 8)
        self.assertEqual(pair["tripletes_ganados"], 2)
        self.assertEqual(pair["tripletes_perdidos"], 1)
        self.assertEqual(pair["delta_pp"], 12.5)
        self.assertLessEqual(pair["p025_pp"], pair["delta_pp"])
        self.assertGreaterEqual(pair["p975_pp"], pair["delta_pp"])

    def test_informe(self):
        path = Path(__file__).with_name("Luz670.csv")
        with path.open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(luz.SETTINGS) * 2 * 5 * 3)
        for r in rows:
            n = int(r["familias"])
            self.assertEqual(n, {0: 1024, 6: 640, 7.5: 256}[float(r["minT90familia"])])
            self.assertEqual(int(r["fechadas"]) + int(r["sin_cifra"]), n)
            self.assertLessEqual(int(r["tripletes_resueltos"]), int(r["aciertos"]))
            self.assertLessEqual(int(r["aciertos"]), int(r["fechadas"]))
            if r["escenario"] == "comun":
                self.assertEqual(r["fp"], r["fechadas"])
                self.assertEqual(r["anticipaciones"], r["fechadas"])
                self.assertEqual(int(r["tripletes_resueltos"]), 0)


if __name__ == "__main__":
    unittest.main()
