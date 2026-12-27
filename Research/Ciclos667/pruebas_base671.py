"""Comprobaciones del lector por lotes frente a la API de una toma de 663C."""

import unittest

import numpy as np
import torch
from dominio596 import family
from tomar663 import read

from base671 import read_batch


def signals():
    rows = [
        s for seed in (16_100_000, 16_100_001) for s in family(seed, bool(seed % 2))
    ]
    return tuple(np.asarray([s[k] for s in rows], dtype="f") for k in (3, 4, 5))


class Base671(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)

    def test_individual(self):
        inputs = signals()
        batch = read_batch(*inputs)
        self.assertEqual(torch.get_num_threads(), 1)
        individual = np.array(
            [read(*row, "663C")[1]["663C"] for row in zip(*inputs, strict=True)]
        )
        self.assertTrue(np.isfinite(individual).any())
        self.assertTrue(np.isnan(individual).any())
        np.testing.assert_allclose(
            batch, individual, rtol=0, atol=0.0002, equal_nan=True
        )

    def test_order_and_missing(self):
        z, q, pos = signals()
        z[1, 1, 1, 1] = np.nan
        q[2, 1, 1] = np.inf
        pos[3] = np.nan
        # Se cruza el límite de bloque con filas repetidas y desordenadas.
        ix = np.random.default_rng(671).permutation(67) % len(z)
        result = read_batch(z, q, pos)
        self.assertTrue(np.isnan(result[1:3]).all())
        missing_pose = read(z[3], q[3], pos[3], "663C")[1]["663C"]
        np.testing.assert_allclose(
            result[3], missing_pose, rtol=0, atol=0.0002, equal_nan=True
        )
        np.testing.assert_allclose(
            read_batch(z[ix], q[ix], pos[ix]),
            result[ix],
            rtol=0,
            atol=0.0002,
            equal_nan=True,
        )

    def test_invalid_or_empty(self):
        z, q, pos = signals()
        self.assertEqual(read_batch(z[:0], q[:0], pos[:0]).shape, (0,))
        self.assertTrue(np.isnan(read_batch(np.full_like(z, np.nan), q, pos)).all())
        for args in ((z[0], q, pos), (z, q[:-1], pos), (z, q, pos[:, :-1])):
            with self.assertRaises(ValueError):
                read_batch(*args)


if __name__ == "__main__":
    unittest.main()
