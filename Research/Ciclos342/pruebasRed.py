"""Pruebas funcionales del lector experimental. Requieren el entorno de investigación."""

import unittest

import numpy as np

from lector346 import display
from politica346 import decide
from tejido343 import counterfactual


class Safety(unittest.TestCase):
    def test_residual(self):
        rest = np.full((1, 150, 3), 100.0)
        gain = np.linspace(0, -8, 38)[:, None] * np.array([[0.25, 0.75, 1.0]])
        observed = (rest + 0.5) * np.exp(gain[:, None] / 100) - 0.5
        _, out = counterfactual({"rgb": np.concatenate([rest, observed])}, gain)
        self.assertLess(abs(out).max(), 1e-10)

    def test_where(self):
        r = {"at": 10.0, "onset": 1.0, "t90": 7.0}
        z = {"start": 1.0, "valid": True, "support": 1.0, "conflict": 0.4}
        cfg = {"soft": 0.5, "strong": 2.0}

        def run(base=r, signal=z, t=6.0, score=1.0):
            return decide(base, -1, signal, {"t": t, "score": score}, cfg)

        self.assertIsNone(run(base=None)["estricto"])
        self.assertIsNone(run(base=None)["amplio"])
        self.assertIsNotNone(run(base=None, score=3.0)["amplio"])
        self.assertIsNone(run(score=0.1)["estricto"])
        self.assertEqual(run(t=8.0)["estricto"]["at"], r["at"])
        self.assertEqual(run(t=7.998)["estricto"]["side"], -1)
        self.assertIn("<8", display(run(t=7.998)))
        self.assertIn("≥8", display(run(t=9.0)))
        for v in (
            {"support": 0.49},
            {"conflict": 4.0},
            {"start": 1.2},
            {"valid": False},
        ):
            a = run(signal={**z, **v}, score=100.0)
            self.assertIsNone(a["estricto"])
            self.assertIsNone(a["amplio"])
            self.assertEqual(a["fecha"]["t"], 7.0)
        with self.assertRaises(ValueError):
            run(t=np.nan)


if __name__ == "__main__":
    unittest.main()
