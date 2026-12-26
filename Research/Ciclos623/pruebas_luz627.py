"""Verifica el contrafactual y su puntuación sin abrir salidas de ningún lector."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import transferencia602

import luz627 as light


class LuzAislada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        light.generate(cls.root)
        cls.a, cls.b = [light.observations(k, cls.root) for k in light.CAMERAS]
        cls.info = light.labels(cls.root)
        cls.y = cls.info["y"]
        cls.zero = np.zeros_like(cls.y)

    def score(self, a, b):
        return light.evaluate(a, b, self.root)

    def test_observaciones(self):
        for obs in (self.a, self.b):
            self.assertEqual(set(obs), {"z", "q", "pos"})
            self.assertEqual(obs["z"].shape, (1024, 121, 21, 3))
            self.assertEqual(obs["q"].shape, (1024, 121, 21))
            self.assertEqual(obs["pos"].shape, (1024, 121, 2))
        for key in ("q", "pos"):
            np.testing.assert_array_equal(self.a[key], self.b[key])
        a, b = self.a["z"], self.b["z"]
        np.testing.assert_array_equal(a[:, :21], b[:, :21])
        np.testing.assert_array_equal(a[..., 2], b[..., 2])

        def center(x):
            return x[:, 20:, :13, 0].astype(float).mean(2)

        np.testing.assert_array_equal(self.y[:, :, 1], center(b) - center(a))
        self.assertFalse(self.y[:, :, [0, 2]].any())
        with self.assertRaises(ValueError):
            light.observations("objetivo", self.root)

    def test_diseno(self):
        self.assertEqual(light.START, 8260000)
        self.assertEqual(light.FAMILIES, 128)
        np.testing.assert_array_equal(
            self.info["grupo"], np.repeat(np.arange(8260000, 8260128), 8)
        )
        k = self.info["deltaKelvinNominal"]
        c = self.info["central"]
        transient = self.info["transitoria"]
        design = 4 * transient + 2 * c + (k > 0)
        # Balance por estrato de duración, sin condicionar por el T90 observado.
        for offset in range(8):
            counts = np.bincount(design[8 * offset :: 64], minlength=8)
            np.testing.assert_array_equal(counts, np.full(8, 2))
        delta = self.y[:, 58, 1]
        np.testing.assert_array_equal(np.sign(delta), -np.sign(k))
        np.testing.assert_array_equal(
            np.abs(delta) > np.abs(self.info["deltaAnillo"][:, 58]), c
        )
        self.assertTrue(np.all(self.y[transient, -1, 1] == 0))
        self.assertTrue(np.all(self.y[~transient, -1, 1] != 0))

    def test_cambio_programado(self):
        for i in range(light.FAMILIES):
            sel = slice(8 * i, 8 * i + 8)
            seed = light.START + i
            gain, *_ = light.field(seed)
            self.assertLess(np.abs(np.exp(gain / 22) - 1).max(), 0.04)
            self.assertTrue(np.all(gain[..., 0] * gain[..., 1] <= 0))
            self.assertTrue(np.all(np.abs(np.diff(gain, axis=0)) < 0.1))
            expected = self.a["z"][sel].copy()
            expected[:, 20:, :, :2] += gain
            np.testing.assert_array_equal(expected, self.b["z"][sel])
            if i % 16 == 0:
                raw = transferencia602.family(seed)
                for j, key in enumerate(("z", "q", "pos"), 3):
                    source = np.stack([r[j] for r in raw]).astype("f")
                    np.testing.assert_array_equal(source, self.a[key][sel])

    def test_reglas_limite(self):
        perfect = self.score(self.zero, self.y)
        json.dumps(perfect, allow_nan=False)
        self.assertEqual(perfect["modelo"], perfect["todoAEntorno"])
        unchanged = self.score(self.y, self.y)
        self.assertEqual(unchanged["modelo"], perfect["sinCambio"])
        self.assertEqual(unchanged["modelo"]["maeRelativo"]["entorno"], 1)
        self.assertEqual(unchanged["modelo"]["ganancia"]["entorno"], 0)
        tissue = self.y[:, :, [1, 0, 2]]
        wrong = self.score(self.zero, tissue)
        self.assertEqual(wrong["modelo"], perfect["todoATejido"])
        self.assertEqual(wrong["modelo"]["errorConjuntoVsTodoATejido"], 1)
        self.assertEqual(wrong["modelo"]["maeCierre"], 0)
        self.assertEqual(wrong["modelo"]["maeRelativo"]["tejido"], 1)

    def test_reparto_e_intervalo(self):
        # Cierre exacto pese a dos fugas. La proyección recupera el signo.
        effect = self.y[:, :, 1:2] * [-0.25, 0.75, 0.50]
        result = self.score(self.y, self.y + effect)
        for k, gain in zip(light.COMPONENTS, (-0.25, 0.75, 0.50), strict=True):
            self.assertAlmostEqual(result["modelo"]["ganancia"][k], gain)
            np.testing.assert_allclose(
                result["ic95Pareado"]["ganancia"][k], [gain, gain]
            )
        self.assertAlmostEqual(result["modelo"]["maeCierre"], 0)
        self.assertAlmostEqual(result["modelo"]["maeRelativo"]["procesador"], 0.5)
        self.assertAlmostEqual(result["modelo"]["maeRelativo"]["tejido"], 0.25)
        self.assertEqual(result["familias"], 128)
        self.assertEqual(result["pares"], 1024)
        self.assertTrue(all(s["familias"] == 64 for s in result["subgrupos"].values()))

    def test_remuestreo_por_familia(self):
        # Asignar todo a entorno solo en las primeras 64 familias.
        effect = self.y.copy()
        effect[512:] = 0
        result = self.score(self.zero, effect)
        lo, hi = result["ic95Pareado"]["ganancia"]["entorno"]
        self.assertLess(lo, result["modelo"]["ganancia"]["entorno"])
        self.assertGreater(hi, result["modelo"]["ganancia"]["entorno"])
        self.assertGreater(hi - lo, 0.12)
        self.assertEqual(result, self.score(self.zero, effect))

    def test_rechaza_errores_o_ausencia_de_senal(self):
        with self.assertRaises(ValueError):
            self.score(self.zero[:-1], self.y)
        invalid = self.y.copy()
        invalid[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            self.score(invalid, self.y)
        for key, value in (("id", self.info["id"][::-1]), ("y", self.zero)):
            bad = {**self.info, key: value}
            with (
                patch.object(light, "labels", return_value=bad),
                self.assertRaises(ValueError),
            ):
                self.score(self.zero, self.y)


if __name__ == "__main__":
    unittest.main()
