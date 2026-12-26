"""Comprobar la intervención óptica sin consultar decisiones de ningún modelo."""

import unittest
from unittest.mock import patch

import numpy as np
import transferencia602

import adversario618 as camera

SEEDS = range(8970104, 8970120)


class Adaptacion(unittest.TestCase):
    def test_preserva_verdad_controles_y_reposo(self):
        for seed in SEEDS:
            original = transferencia602.family(seed)
            changed = camera.family(seed)
            self.assertEqual(len(changed), 8)
            self.assertEqual(sum(r[1] > 0 for r in changed), 1)
            self.assertEqual(sum(r[0] == "pendiente" for r in changed), 1)
            for before, after in zip(original, changed, strict=True):
                for i in (0, 1, 2, 4, 5):
                    np.testing.assert_array_equal(before[i], after[i], strict=True)
                name, d, path, z, _, _ = after
                self.assertEqual(name == "llega", d > 0)
                self.assertEqual(name == "llega", path[80] >= 0.9)
                if name not in {"llega", "pendiente"}:
                    self.assertLess(np.max(path), 0.9)
                np.testing.assert_array_equal(z[:21], before[3][:21])
                self.assertGreater(np.max(np.abs(z - before[3])), 1e-5)
                self.assertLessEqual(np.max(np.abs(z - before[3])), 0.55 + 1e-12)

    def test_causalidad_y_sin_mezcla_entre_tomas(self):
        seed = SEEDS[0]
        z = np.stack([r[3] for r in transferencia602.family(seed)])
        snapshot = z.copy()
        a = camera.adapt(z, seed)
        np.testing.assert_array_equal(snapshot, z)
        other = z.copy()
        other[1:] += 100
        other[0, 82:] -= 100
        b = camera.adapt(other, seed)
        np.testing.assert_array_equal(a[0, :82], b[0, :82])
        # El primer cuadro alterado recibe la misma corrección que antes.
        np.testing.assert_allclose(b[0, 82] - a[0, 82], -100, atol=1e-12, rtol=0)
        np.testing.assert_array_equal(a[0], camera.adapt(z[0], seed))
        np.testing.assert_array_equal(a, camera.adapt(z[::-1], seed)[::-1])

    def test_sin_acceso_a_etiquetas(self):
        seed = SEEDS[1]
        rows = transferencia602.family(seed)
        fake = [
            (name, d, path, rows[0][3], q, pos) for name, d, path, _, q, pos in rows
        ]
        with patch.object(transferencia602, "family", return_value=fake):
            changed = camera.family(seed)
        for row in changed[1:]:
            np.testing.assert_array_equal(row[3], changed[0][3])

    def test_memoria_de_la_camara(self):
        z = np.zeros((121, 21, 3))
        np.testing.assert_array_equal(camera.adapt(z, SEEDS[0]), z)
        z[20:80] = [-0.8, 0.0, 1.1]
        for seed in SEEDS:
            a = camera.adapt(z, seed)
            np.testing.assert_array_equal(a[..., 1], 0)
            self.assertTrue((np.diff(a[20:80, :, 0], axis=0) > 0).all())
            self.assertTrue((np.diff(a[20:80, :, 2], axis=0) < 0).all())
            # Al cesar el cambio queda una corrección residual que se atenúa.
            self.assertTrue((a[80, :, 0] > 0).all())
            self.assertTrue((np.diff(a[80:, :, 0], axis=0) < 0).all())

    def test_campos_exportados(self):
        from datos602 import generate

        for seed in SEEDS[::3]:
            control, reference = generate(("otrasLuces", seed))
            rows, observed = camera._observations(seed)
            self.assertEqual(rows, control)
            self.assertEqual(set(observed), {"z", "q", "pos"})
            for channel in ("q", "pos"):
                np.testing.assert_array_equal(
                    observed[channel], reference[channel], strict=True
                )
            np.testing.assert_allclose(
                observed["z"], camera.adapt(reference["z"], seed), atol=2e-6, rtol=0
            )

    def test_descarta_entradas_invalidas(self):
        for bad in [np.zeros((121, 13, 3)), np.full((121, 21, 3), np.nan)]:
            with self.assertRaises(ValueError):
                camera.adapt(bad, SEEDS[0])


if __name__ == "__main__":
    unittest.main()
