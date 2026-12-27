"""Pruebas del objetivo cromático sintético. Sin predicciones ni capturas humanas."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import desafio594
import dominio596
import fisica590
import numpy as np
import transferencia602

from objetivo608 import color, family

ENGINES = {
    "590": fisica590,
    "594": desafio594,
    "596": dominio596,
    "602": transferencia602,
}
SEEDS = range(8490000, 8490008)


class Contrafactual(unittest.TestCase):
    def test_observaciones_y_estado_aleatorio_identicos(self):
        # Comparar la ruta pública sin observador con la supervisada.
        default_rng = np.random.default_rng
        generators = []

        def spy(*args, **kwargs):
            rng = default_rng(*args, **kwargs)
            generators.append(rng)
            return rng

        for key, engine in ENGINES.items():
            opts = ({}, {"shift": True}) if key in ("590", "596") else ({},)
            for opt in opts:
                with self.subTest(engine=key, opt=opt):
                    generators.clear()
                    with patch.object(np.random, "default_rng", spy):
                        rows = engine.family(SEEDS[0], **opt)
                        supervised, _ = family(key, SEEDS[0], **opt)
                    first, second = generators
                    self.assertEqual(
                        first.bit_generator.state, second.bit_generator.state
                    )
                    for a, b in zip(rows, supervised, strict=True):
                        for x, y in zip(a, b, strict=True):
                            np.testing.assert_array_equal(x, y, strict=True)

    def test_curva_cromatica_y_desfase(self):
        for key in ENGINES:
            for seed in SEEDS:
                with self.subTest(engine=key, seed=seed):
                    rows, clean = family(key, seed, bool(seed % 2))
                    self.assertEqual(clean.shape, (8, 101, 13, 3))
                    self.assertEqual(clean.dtype, np.float32)
                    self.assertTrue(np.isfinite(clean).all())
                    np.testing.assert_array_equal(clean[2:6], 0)
                    for i in (0, 1, 6, 7):
                        np.testing.assert_array_equal(clean[i, 0], clean[0, 0])
                        self.assertTrue((clean[i, 0, :, 0] < 0).all())
                        self.assertTrue((clean[i, 0, :, 2] > 0).all())
                        self.assertTrue((np.diff(clean[i, :, :, 0], axis=0) >= 0).all())
                        # El 596 define la media sin ponderar. 590 y 594 ponderan
                        # por amplitud. El hombro de 602 perturba esa identidad.
                        a = clean[i, :, :, 0].astype(float)
                        if key == "596":
                            deficit = (a / a[0]).mean(-1)
                        else:
                            deficit = a.mean(-1) / a[0].mean()
                        tol = 0.005 if key == "602" else 1e-7
                        np.testing.assert_allclose(
                            1 - deficit, rows[i][2], atol=tol, rtol=0
                        )
                    # El reposo no debe imponerse al final de una detención.
                    self.assertTrue((clean[[1, 6], -1, :, 0] < 0).all())

    def test_diferencia_difusa_590(self):
        # La pareja llegada / detención comparte luz, movimiento y ruido de
        # lectura. Restar las salidas difusas elimina esas perturbaciones.
        for seed in SEEDS:
            rows, y = family("590", seed, seed % 2)
            difference = rows[0][6][20:, :13] - rows[1][6][20:, :13]
            np.testing.assert_allclose(y[0] - y[1], difference, atol=2e-7, rtol=0)

    def test_copia_594_y_primera_referencia_rechazada(self):
        original = desafio594._render
        calls = []

        def reject_once(*args, **kwargs):
            rows = original(*args, **kwargs)
            calls.append(rows)
            if len(calls) == 1:
                rows[0][3][:10] = 1
            return rows

        with patch.object(desafio594, "_render", reject_once):
            rows, y = family("594", SEEDS[-1])
        self.assertGreater(len(calls), 1)
        self.assertIs(rows, calls[-1])
        for a, b in zip(rows[0][3:], rows[3][3:], strict=True):
            np.testing.assert_array_equal(a, b)
        self.assertTrue(y[0].any())
        np.testing.assert_array_equal(y[3], 0)
        a = y[0, :, :, 0].astype(float)
        np.testing.assert_allclose(1 - a.mean(-1) / a[0].mean(), rows[0][2], atol=1e-7)

    def test_respuesta_tonal_602(self):
        capture = transferencia602._capture

        def generate(gamma, shoulder):
            def camera(*args, on_response):
                on_response(gamma, shoulder, 0.0)
                return capture(*args)

            with patch.object(transferencia602, "_capture", camera):
                return family("602", SEEDS[0])[1]

        linear = generate(1.0, 0.0)
        np.testing.assert_allclose(generate(0.5, 0.0), linear / 2, atol=1e-7)
        reduced = generate(1.0, 0.7)
        self.assertTrue((reduced[0, 0, :, 2] < linear[0, 0, :, 2]).all())

    def test_escala_y_contratos(self):
        sample = np.broadcast_to(np.log([6, 3, 1.5]), (8, 101, 13, 3))
        np.testing.assert_allclose(color(sample)[0, 0, 0], 22 * np.log([2, 0.5, 3]))
        with self.assertRaises(ValueError):
            family("otro", SEEDS[0])
        for invalid in (np.full_like(sample, np.nan), sample[:, :-1]):
            with self.assertRaises(ValueError):
                color(invalid)


class Alineacion(unittest.TestCase):
    def test_reproduce_mezcla_y_descarta_desalineaciones(self):
        from datos602 import family as original

        from patron608 import KINDS, SERIES, family602, save_block

        with TemporaryDirectory() as root:
            path = Path(root) / "raw00128.npz"
            target = path.with_name("clean00128.npy")
            for name in SERIES:
                with self.subTest(name=name):
                    ids = SEEDS[:3]
                    rows = [r for s in ids for r in original(KINDS.get(name, name), s)]
                    raw = {
                        k: np.stack([r[i] for r in rows]).astype("f")
                        for i, k in enumerate(("z", "q", "pos"), 3)
                    }
                    np.savez(path, **raw)
                    before = path.read_bytes()
                    self.assertEqual(
                        save_block(path, name, ids[0], len(ids)), len(rows)
                    )
                    self.assertEqual(before, path.read_bytes())
                    expected = np.concatenate([family602(name, s)[1] for s in ids])
                    np.testing.assert_array_equal(
                        np.load(target), expected, strict=True
                    )
                    target.unlink()
                    for k in ("z", "q", "pos"):
                        bad = raw[k].copy()
                        bad[-1] = 123
                        np.savez(path, **{**raw, k: bad})
                        with self.assertRaisesRegex(ValueError, f"{k} no coincide"):
                            save_block(path, name, ids[0], len(ids))
                        self.assertFalse(target.exists())
            self.assertEqual(list(Path(root).iterdir()), [path])

    def test_falla_si_no_existe_objetivo(self):
        from patron608 import generate

        with self.assertRaises(ValueError):
            generate("swift612")


if __name__ == "__main__":
    unittest.main()
