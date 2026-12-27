"""Pruebas reproducibles en CPU sin banco de vídeos ni etiquetas."""

import unittest

import numpy as np

from fisica176 import AXIS, filter_batch, infer, particles


class TestFisica(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(176).normal(0, 0.3, (5, 38, 244)).astype("f")

    def test_causal(self):
        expected = infer(self.x)
        for k in range(1, 38):
            other = self.x.copy()
            other[:, k:] = self.x[::-1, k:]
            got = infer(other)
            np.testing.assert_allclose(got[:, :k], expected[:, :k], rtol=0, atol=1e-6)

    def test_partition(self):
        data = np.repeat(self.x, 15, axis=0)
        out = infer(data)
        self.assertEqual(out.dtype, np.float32)
        self.assertEqual(out.shape, (75, 38, 39))
        self.assertTrue((out >= 0).all())
        np.testing.assert_allclose(out.sum(-1), 1, rtol=0, atol=1e-6)
        np.testing.assert_allclose(out[::15], infer(self.x), rtol=0, atol=1e-6)
        data[:, :, :178] = 0
        np.testing.assert_array_equal(out, infer(data))

    def test_reject(self):
        with self.assertRaises(ValueError):
            infer(self.x[:, :30])
        self.x[-1, 0, 182] = np.nan
        with self.assertRaises(ValueError):
            infer(self.x)

    def test_clocks(self):
        d, prior, n = particles()
        self.assertAlmostEqual(float(np.exp(prior).sum()), 1.0, places=5)
        crosses = np.argmax(d[:, :n] <= 0.100001, axis=0)
        np.testing.assert_array_equal(
            crosses, np.repeat(np.arange(len(AXIS)), n // len(AXIS))
        )
        self.assertTrue((d[:, n:-1] > 0.10).all())
        self.assertTrue((d[:, -1] == 0).all())
        full = d[:, :n:2]
        stopped = d[:, n : n + n // 2]
        np.testing.assert_array_equal(np.maximum(0.106, full), stopped)

    def test_twins(self):
        d, _, n = particles()
        j = 26 * 9 + 3
        pair = d[:, [2 * j, n + j]].T
        fork = np.flatnonzero(pair[0] != pair[1])[0]
        self.assertGreater(fork, 15)
        post, trace = filter_batch(pair, np.full_like(pair, 0.014), True)
        np.testing.assert_array_equal(post[0, :fork], post[1, :fork])
        self.assertGreater(post[1, -1, 38], post[0, -1, 38])
        self.assertTrue(np.isfinite(trace).all())


if __name__ == "__main__":
    unittest.main()
