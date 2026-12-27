"""Pruebas de la separación de las redes y de publicación segura."""

import unittest

import numpy as np
import torch

from prueba302 import crossing
from senales301 import AXIS, evidence, model, signals
from train300 import apply_field, fields, geometry, intervene, stretch


class Signals(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        rng = np.random.default_rng(304)
        self.x = torch.tensor(rng.normal(0, 0.14, (3, 38, 92)), dtype=torch.float32)
        self.x[1] = self.x[0]

    def test_geometry(self):
        from atlas80 import GRID

        np.testing.assert_allclose(GRID[:13], geometry().numpy(), atol=1e-6)

    def test_inverse(self):
        u = torch.full((3, 16), 0.25)
        b, shift = intervene(self.x, u, geometry())
        torch.testing.assert_close(apply_field(b, -shift), self.x)
        self.assertGreater(shift.abs().max().item(), 0.02)
        before, p = fields(self.x)
        after, q = fields(b)
        torch.testing.assert_close(before[..., 3:], after[..., 3:])
        torch.testing.assert_close(p[..., 3], q[..., 3])

    def test_time_and_censor(self):
        torch.testing.assert_close(stretch(self.x, torch.ones(3)), self.x)
        v = np.stack([0.1 - 0.01 * (AXIS - 7.25), np.full(38, 0.11)])
        np.testing.assert_allclose(crossing(v), [7.25, np.nan], equal_nan=True)

    def test_separate(self):
        with torch.no_grad():
            for i in range(8):
                m = model(i)
                o = m(self.x)[0]
                if i < 4:
                    self.assertFalse(hasattr(m, "location"))
                    self.assertEqual(o.shape, (3,))
                else:
                    self.assertFalse(hasattr(m, "cross"))
                    self.assertTrue(
                        (o[:, 0] < o[:, 1]).all() and (o[:, 1] < o[:, 2]).all()
                    )

    def test_independent(self):
        all_signals = signals(self.x)
        single = signals(self.x[:1])
        for k, z in all_signals.items():
            self.assertTrue(np.isfinite(z).all())
            np.testing.assert_allclose(z[:1], single[k], atol=3.0e-5)
            np.testing.assert_allclose(z[:1], z[1:2], atol=3.0e-5)

    def test_reader(self):
        from lector304 import batch, show

        self.assertEqual(show(8.0), "≥8 s")
        self.assertEqual(show(7.25), "7,25 s")
        a = {"profile": self.x.numpy(), "start": np.array([1.0, 0.0, -0.1])}
        raw = np.ones((3, 39, 150, 4))
        with self.assertRaisesRegex(ValueError, "etiquetas"):
            batch(dict(a, seed=np.arange(3)), raw)
        with self.assertRaisesRegex(ValueError, "Retirada"):
            batch(a, raw)
        with self.assertRaisesRegex(ValueError, "Dimensiones"):
            batch(a, raw[:2])

    def test_decision(self):
        from unittest.mock import patch

        from regla304 import calibration, choose, intervals

        n = 7
        zeros = np.zeros(n)
        ones = np.ones(n)
        t = ones * 6.3
        a = {
            "admitted": np.arange(n) < 3,
            "t": t,
            "veto": zeros.astype(bool),
            "available": ones.astype(bool),
            "late": ones,
            "stop": zeros,
            "width": 0.25 * ones,
            "post": np.column_stack([t, t, t]),
        }
        e = {
            "floor": ones,
            "tail": zeros,
            "sd": zeros.copy(),
            "width": 0.5 * ones,
            "hi": ones * 7,
            "drift": np.arange(n) == 1,
            "shaft": zeros,
            "z": zeros,
            "halo": zeros,
            "turn": zeros,
            "prob": ones.copy(),
            "date": t,
            "cross": t + 1,
            "correlation": zeros,
        }
        r = {
            "event": ones.copy(),
            "large": zeros,
            "joint": zeros.copy(),
            "miss": zeros.copy(),
            "after": zeros,
            "absolute": zeros,
        }
        e["prob"][1] = 0.8
        r["joint"][2] = 0.30
        r["miss"][2] = 0.40
        e["hi"][4] = 8
        r["event"][5] = 0.2
        e["sd"][6] = 0.31
        with (
            patch("regla304.measures", return_value=None),
            patch("regla304.allowed", return_value=ones.astype(bool)),
        ):
            keep, date, scale, why, _ = choose(a, e, r)
        np.testing.assert_array_equal(
            keep, [True, False, False, True, False, False, False]
        )
        np.testing.assert_allclose(date[keep], [6.3, 6.42])
        self.assertEqual(
            why.tolist(),
            [
                "previa",
                "iluminación",
                "sesgo compartido",
                "adicional",
                "frontera",
                "existencia",
                "intervalo ancho",
            ],
        )
        lo, hi = intervals(date, scale, calibration())
        self.assertTrue(((lo < date) & (date < hi)).all())

    def test_invalid(self):
        raw = np.ones((3, 39, 150, 4))
        raw[2, 0, 0, 1] = np.inf
        with self.assertRaises(ValueError):
            evidence(self.x.numpy(), raw)
        with self.assertRaises(ValueError):
            evidence(self.x.numpy()[:1], raw)


if __name__ == "__main__":
    unittest.main()
