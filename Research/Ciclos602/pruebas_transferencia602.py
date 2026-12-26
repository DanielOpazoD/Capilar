"""Pruebas físicas y del emparejamiento sin abrir predicciones o bancos de examen."""

import unittest
from unittest.mock import patch

import numpy as np
from dominio596 import CASES, DUR

import transferencia602 as sim

SEEDS = range(6079500, 6079564)


class Transferencia(unittest.TestCase):
    def test_contrato(self):
        counts = np.zeros(8, dtype=int)
        for seed in SEEDS:
            trial = sim.family(seed)
            self.assertEqual(tuple(r[0] for r in trial), CASES)
            dt = trial[0][1]
            counts[np.searchsorted(DUR, dt, side="right") - 1] += 1
            for i, (name, d, path, z, q, pos) in enumerate(trial):
                self.assertEqual(
                    (path.shape, z.shape, q.shape, pos.shape),
                    ((101,), (121, 21, 3), (121, 21), (121, 2)),
                )
                self.assertTrue(all(np.isfinite(a).all() for a in (path, z, q, pos)))
                self.assertTrue(np.all((0 <= path) & (path <= 1)))
                self.assertEqual(path[0], 0.0)
                self.assertTrue(np.all(np.diff(path) >= 0))
                self.assertEqual(np.any(path), i in (0, 1, 6, 7))
                self.assertEqual(path[80] >= 0.90, name == "llega")
                if i == 0:
                    crossing = np.flatnonzero(path >= 0.90)[0]
                    self.assertLess((crossing - 1) / 10, d)
                    self.assertLessEqual(d, crossing / 10)
                else:
                    self.assertEqual(d, 0.0)
                    if i != 7:
                        self.assertLess(path.max(), 0.90)
                # Los ocho escenarios arrancan con idéntica óptica y postura.
                np.testing.assert_array_equal(pos, trial[0][5])
                np.testing.assert_array_equal(z[:20], trial[0][3][:20])
                np.testing.assert_array_equal(q[:20], trial[0][4][:20])
                np.testing.assert_allclose(np.median(z[:10], axis=0), 0.0, atol=1e-12)
                np.testing.assert_allclose(np.median(q[:10], axis=0), 0.0, atol=1e-12)
            # Antes de frenarse, las recuperaciones parciales tienen el mismo
            # prefijo que la completa, hasta la primera diferencia tisular.
            for i in (1, 6):
                j = np.flatnonzero(trial[0][2] != trial[i][2])[0] + 20
                for col in (3, 4):
                    np.testing.assert_array_equal(trial[0][col][:j], trial[i][col][:j])
        np.testing.assert_array_equal(counts, 8)

    def test_media_anatomica(self):
        # Comprobar las 13 zonas en una malla que incluye exactamente el 90 %.
        y = np.linspace(0, 1, 101)[:, None]
        for seed in SEEDS:
            w, lag = sim._footprint(np.random.default_rng(seed))
            self.assertTrue((w > 0).all())
            local = 1 - (1 - y) * (1 - y * lag)
            self.assertTrue(np.all(np.diff(local, axis=0) > 0))
            avg = np.average(local[:, :13], axis=1, weights=w[:13])
            np.testing.assert_allclose(avg, y[:, 0], atol=5e-15, rtol=0)
            self.assertGreater(np.std(local[90, :13]), 0.0)
        for d in (1, 3, 7.99, 8.02, 10.5):
            for g, r in ((0.71, 0.035), (2.17, 0.33)):
                self.assertAlmostEqual(sim._response(d, d, g, r), 0.90)

    def test_captura_pareada(self):
        # Las diferencias no dependen del orden del lote ni de la clase.
        capture = sim._capture

        def inspect(diffuse, spec, strain, rng):
            self.assertTrue((diffuse > 0).all())
            self.assertTrue((spec >= 0).all())
            self.assertTrue(np.isfinite(strain).all())
            other = np.random.default_rng()
            other.bit_generator.state = rng.bit_generator.state
            reverse = capture(diffuse[::-1], spec[::-1], strain[::-1], other)
            direct = capture(diffuse, spec, strain, rng)
            for a, b in zip(reverse, direct, strict=True):
                np.testing.assert_array_equal(a[::-1], b)
            return direct

        with patch.object(sim, "_capture", inspect):
            trial = sim.family(SEEDS[0])
        again = sim.family(SEEDS[0])
        for a, b in zip(trial, again, strict=True):
            for x, y in zip(a, b, strict=True):
                np.testing.assert_array_equal(x, y)


if __name__ == "__main__":
    unittest.main()
