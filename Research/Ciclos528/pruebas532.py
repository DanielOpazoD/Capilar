import unittest
import numpy as np
from cierre532 import fit, signals
from tejido529 import TIMES
from inferir531 import predict


class Pruebas(unittest.TestCase):
    def test_curva(self):
        y = 0.4 * np.exp(-np.log(10) * TIMES / 1.30) + 0.03
        d = fit(y, len(y))
        self.assertAlmostEqual(d["tau"], 1.3, delta=0.014)
        self.assertGreater(d["bic"], 10)
        self.assertLess(fit(0.15 - 0.02 * TIMES, len(y))["bic"], 0)

    def test_referencia(self):
        x = np.random.default_rng(532).uniform(45, 175, (19, 44))
        local = signals(x)[0]
        x[:, :39] *= np.tile([1.0, 1.09, 0.93], 13)[None, :]
        np.testing.assert_allclose(local, signals(x)[0], atol=1e-6)

    def test_prefijo(self):
        x = np.random.default_rng(42).uniform(60, 140, (2, 19, 44)).astype("f")
        x[:, :, 39:] = 1
        x[1, :14] = x[0, :14]
        p = predict(x)
        np.testing.assert_allclose(p[0, :, :14], p[1, :, :14], atol=1e-6)
