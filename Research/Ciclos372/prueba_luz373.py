"""Ejecutar con el entorno de 366. Las pruebas solo usan perfiles ya abiertos."""

import itertools
import unittest

import numpy as np

from luz373 import _features, _support, infer


class Trayectorias(unittest.TestCase):
    def test_misma_luz(self):
        # Ambas condiciones parecen posibles por separado, pero una exige luz
        # negativa y la otra positiva. El solapamiento es vacío.
        m = np.array([[0.01, -0.03], [-0.01, -0.01], [-0.03, 0.01]])
        f, _, best = _support(np.tile(m[:, :, None], (1, 2, 1)))
        self.assertEqual(f[0], 0)
        self.assertAlmostEqual(best[0], -0.01)

    def test_intermedio(self):
        # Ninguna de las tres luces discretas sirve. Las rectas se cruzan
        # a mitad del primer tramo, con 0,01 de margen simultáneo.
        m = np.array([[0.03, -0.01], [-0.01, 0.03], [-0.1, 0.04]])
        f, _, best = _support(np.tile(m[:, :, None], (1, 2, 1)))
        self.assertAlmostEqual(f[0], 0.25)
        self.assertAlmostEqual(best[0], 0.01)

    def test_planas(self):
        m = np.broadcast_to([-0.01, 0, 0.01], (3, 4, 3))
        f, soft, best = _support(m)
        np.testing.assert_equal(f, [0, 0, 1])
        np.testing.assert_allclose(best, [-0.01, 0, 0.01])
        self.assertAlmostEqual(soft[1], 0.5)

    def test_cuadratura_independiente(self):
        rng = np.random.default_rng(373)
        m = rng.uniform(-0.1, 0.1, size=(3, 4, 24))
        f, soft, best = _support(m)
        # Comparar con un barrido fino independiente del cálculo geométrico.
        grid = (np.arange(8192) + 0.5) / 8192
        envelope = np.concatenate(
            [
                (left[..., None] * (1 - grid) + right[..., None] * grid).min(axis=0)
                for left, right in itertools.pairwise(m)
            ],
            axis=-1,
        )
        np.testing.assert_allclose(f, (envelope > 0).mean(axis=-1), atol=0.00013)
        np.testing.assert_allclose(best, envelope.max(axis=-1), atol=0.000013)
        np.testing.assert_allclose(
            soft, (1 / (1 + np.exp(-envelope / 0.005))).mean(axis=-1), atol=0.005
        )

    def test_signo(self):
        d = np.broadcast_to(np.linspace(0.5, 0.08, 38), (2, 3, 1, 38)).copy()
        d[:, 0] += 0.04
        d[:, 2] -= 0.04
        t = np.ones((2, 3, 1))
        x = np.zeros((1, 38, 26))
        x[:, -2:, 18] = -1
        x[:, -2:, 19] = 2
        a = _features(d, t, x)
        b = _features(d[:, ::-1], t, x)
        for k in ("drift8", "drift_end"):
            self.assertLess(a[k][0], 0)
            self.assertAlmostEqual(a[k][0], -b[k][0])
        self.assertEqual(a["ref_drift"][0], -1)
        self.assertEqual(a["shaft_drift"][0], 2)
        self.assertEqual(a["reversal"][0], 0)
        self.assertGreater(a["drop_min"][0], 0)
        self.assertGreater(a["joint"][0], 0)
        self.assertLess(a["joint"][0], 1)
        self.assertAlmostEqual(a["joint"][0], b["joint"][0])


class Abiertos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        from intermedio368 import input_cache

        torch.set_num_threads(1)
        cls.x = input_cache("oldEstres")
        cls.f = infer(cls.x)

    def test_lote(self):
        for v in self.f.values():
            self.assertEqual(v.shape, (300,))
            self.assertTrue(np.isfinite(v).all())
        for i in (0, 255, 256, 299):
            one = {k: tuple(a[i : i + 1] for a in data) for k, data in self.x.items()}
            result = infer(one)
            for k, v in self.f.items():
                np.testing.assert_allclose(result[k][0], v[i], atol=1e-4, err_msg=k)

    def test_reloj(self):
        from inferir368 import compare_arms

        q = compare_arms(self.x)
        mean = np.mean([[r["mean"] for r in rs] for rs, _ in q.values()], axis=0)
        np.testing.assert_allclose(self.f["clock"], mean, atol=1e-5)

    def test_no_finito(self):
        x = {k: tuple(a[:1].copy() for a in data) for k, data in self.x.items()}
        x["plus"][0][0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            infer(x)


if __name__ == "__main__":
    unittest.main()
