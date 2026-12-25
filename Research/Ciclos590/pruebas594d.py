"""Pruebas del desafío. No se cargan pesos ni se abren resultados de evaluación."""

import unittest
from unittest.mock import patch

import numpy as np
from observacion576 import features

import desafio594 as bank
from optica590 import observe

# Fuera de las series reservadas para entrenamiento y examen.
START = 927840


class TestTransfer(unittest.TestCase):
    def test_contract(self):
        for seed in range(START, START + 48):
            rows = bank.family(seed)
            self.assertEqual(tuple(row[0] for row in rows), bank.CASES)
            for i, (_, d, y, z, q, gyro) in enumerate(rows):
                self.assertEqual(y.shape, (101,))
                self.assertEqual(z.shape, (121, 21, 3))
                self.assertEqual(q.shape, (121, 21))
                self.assertEqual(gyro.shape, (121, 2))
                for a in (y, z, q, gyro):
                    self.assertTrue(np.isfinite(a).all())
                self.assertTrue(np.min(np.diff(y)) >= 0)
                self.assertEqual(y[0], 0)
                if i == 0:
                    self.assertTrue(bank.DUR[seed % 8] <= d < bank.DUR[seed % 8 + 1])
                    self.assertEqual(np.flatnonzero(y >= 0.9)[0], int(np.ceil(10 * d)))
                else:
                    self.assertEqual(d, 0)
                    self.assertLess(y[80], 0.9)
                    if i != 7:
                        self.assertLess(y[-1], 0.9)
                if i == 1:
                    self.assertTrue(0.87 <= y[-1] < 0.8998)
                if i == 6:
                    self.assertTrue(0.68 <= y[-1] < 0.87)
                if i in (2, 3, 4, 5):
                    self.assertTrue((y == 0).all())

    def test_no_origin_bits(self):
        # El reposo y TODO el giro son iguales dentro de la familia.
        for seed in range(START, START + 48):
            rows = bank.family(seed)
            for i, (_, _, _, z, q, gyro) in enumerate(rows):
                self.assertTrue(np.array_equal(rows[0][3][:20], z[:20]))
                self.assertTrue(np.array_equal(rows[0][4][:20], q[:20]))
                self.assertTrue(np.array_equal(rows[0][5], gyro))
                if i != 4:
                    self.assertTrue(np.array_equal(rows[0][3][:, 13:], z[:, 13:]))
                else:
                    self.assertFalse(np.array_equal(rows[0][3][:, 13:], z[:, 13:]))
                self.assertEqual(z.tobytes() == rows[0][3].tobytes(), i in (0, 3))
            arrived = rows[0]
            twin = rows[3]
            for j in (3, 4, 5):
                self.assertEqual(arrived[j].tobytes(), twin[j].tobytes())
                self.assertFalse(np.shares_memory(arrived[j], twin[j]))
            self.assertEqual(
                features(*arrived[3:]).tobytes(), features(*twin[3:]).tobytes()
            )

            visible = observe(*arrived[3:])
            self.assertEqual(visible.tobytes(), observe(*twin[3:]).tobytes())
            self.assertTrue((visible[:, -4:] == 0).all())

    def test_reproducible(self):
        for a, b in zip(bank.family(START), bank.family(np.int64(START)), strict=True):
            self.assertEqual(a[:2], b[:2])
            for p, q in zip(a[2:], b[2:], strict=True):
                self.assertEqual(p.tobytes(), q.tobytes())

    def test_strata(self):
        cells = {(seed % 8, *bank.profile(seed)) for seed in range(START, START + 48)}
        self.assertEqual(
            cells,
            {
                (duration, low, k)
                for duration in range(8)
                for low in (True, False)
                for k in range(3)
            },
        )

    def test_reference(self):
        for seed in range(START, START + 96):
            _, _, _, z, q, g = bank.family(seed)[0]
            a = z[:10]
            self.assertTrue((np.abs(np.median(a, axis=0)) <= 1e-6).all())
            self.assertTrue((np.abs(np.median(q[:10], axis=0)) <= 1e-6).all())
            self.assertTrue((g[0] == 0).all())
            self.assertTrue((np.median(np.abs(a), axis=0) <= [0.20, 0.35, 0.35]).all())
            drift = np.abs(np.median(a[:5], axis=0) - np.median(a[5:], axis=0))
            self.assertTrue((drift <= [0.33, 0.55, 0.55]).all())

    def test_tail_cannot_inform_prefix(self):
        orig = bank._measure

        def distort(rgb, texture, roughness, veil, *args):
            rgb[:, 101:] *= 0.77
            texture[101:] += 5
            return orig(rgb, texture, roughness, veil, *args)

        for seed in range(START, START + 48, 8):
            trial = bank.family(seed)
            with patch.object(bank, "_measure", distort):
                modified = bank.family(seed)
            for a, b in zip(trial, modified, strict=True):
                for j in (3, 4):
                    self.assertTrue(np.array_equal(a[j][:101], b[j][:101]))
                    self.assertFalse(np.array_equal(a[j][101:], b[j][101:]))
                self.assertTrue(
                    np.array_equal(features(*a[3:])[:81], features(*b[3:])[:81])
                )

                self.assertTrue(
                    np.array_equal(observe(*a[3:])[:81], observe(*b[3:])[:81])
                )

    def test_sensor(self):
        val = np.full((1, 121, 21, 3), 64.0)
        val[:, 19] = 32
        val[:, 20:] = [64, 128, 96]
        aux = np.zeros((121, 21))
        z, q = bank._measure(val, aux, aux, aux, 1 / 32, 0.22)
        # El salto desde el último cuadro anterior a la compresión se aísla.
        np.testing.assert_allclose(z[0, 20, 0], 22 * np.log([0.5, 0.75, 2]), atol=1e-6)
        self.assertTrue(np.all(q == 0))


if __name__ == "__main__":
    unittest.main()
