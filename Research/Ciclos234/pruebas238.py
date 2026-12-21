"""Propiedades del lector y del protocolo. No requieren mirar etiquetas del examen."""

import unittest
import numpy as np
from persistencia234 import spatial, confirmations, END
from regla238 import horizon, checks, timing, choose
from metricas239 import compare, summary
from lector238 import display


class Tests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(235)
        self.x = self.rng.normal(size=(6, 38, 92)) * 0.1
        self.x[:, :, 3] = 0.9
        self.t = np.array([1.5, 2.38, 4.76, 5.5, 6.885, 8.25])

    def test_prefix(self):
        stage, valid = confirmations(spatial(self.x), self.t)
        for j, delay in enumerate([0.25, 0.5, 1]):
            x = self.x.copy()
            x[END[None, :] > self.t[:, None] + delay] += self.rng.normal(size=92)
            diff, ok = confirmations(spatial(x), self.t)
            np.testing.assert_array_equal(stage[:, j], diff[:, j])
            np.testing.assert_array_equal(valid, ok)

    def test_last_window(self):
        stage, valid = confirmations(spatial(self.x), np.full(len(self.t), 9.5))
        self.assertTrue(valid[:, 0].all())
        self.assertFalse(valid[:, 1:].any())
        self.assertFalse(stage[:, 1:].any())

    def test_missing(self):
        stage, valid = confirmations(spatial(self.x), np.full(len(self.t), 0.55))
        self.assertFalse(valid.any())
        self.assertFalse(stage.any())

    def test_achromatic(self):
        x = self.x.copy()
        for i in [0, 7] + list(range(14, 66, 4)):
            x[:, :, i : i + 3] += 0.4
        np.testing.assert_allclose(
            spatial(x)[:, :, :9], spatial(self.x)[:, :, :9], atol=1e-10
        )

    def test_opposite(self):
        x = np.zeros((1, 38, 92))
        skin = x[:, :, 14:66].reshape(1, 38, 13, 4)
        skin[:, 2:, 5, 1] = 1
        skin[:, 2:, 9, 1] = -1
        self.assertGreater(spatial(x)[0, 2, -1], 0.0)
        self.assertEqual(spatial(x)[0, 2, 0], 0.0)

    def test_timing(self):
        z = np.ones((6, 11)) * 5
        a = dict(t=self.t, med=self.t + 0.5, c=np.arange(6) < 3)
        dt = timing(a, z, dict(linear=1, trees=1, mix=0.25)) - a["t"]
        np.testing.assert_allclose(dt, [0.09] * 3 + [0.18] * 3)

    def test_horizons(self):
        z = np.array([[1, -1, 0], [0, 1, 1], [0, 0, 1], [0, 0, 0.0]])
        v = np.ones_like(z, bool)
        v[-1, -1] = False
        i, _ = horizon(dict(valid=v), z)
        self.assertEqual(i.tolist(), [0, 1, 2, -1])
        np.testing.assert_array_equal(horizon(dict(valid=v), z, 1)[0], np.ones(4))

    def test_no_confirmation(self):
        a = {
            k: np.ones(6) * v
            for k, v in dict(
                prior=5,
                risk=5,
                near=0.01,
                tail=0.04,
                delay=0.05,
                spread=0.1,
                accuracy=0.99,
            ).items()
        }
        a.update(
            c=np.zeros(6, bool),
            h=np.ones(6, bool),
            t=self.t,
            valid=np.zeros((6, 3), bool),
        )
        z = np.ones((6, 11)) * 4
        z[:, :3] = -30
        z[:, 10] = 0.05
        u = checks(a, z)
        self.assertFalse(
            choose(
                a, z, u, dict(margin=3, wide=0.95, quality=0.7, mae=0.28, spread=0.5)
            ).any()
        )

    def test_limit(self):
        self.assertEqual(display({"238": dict(t90=8)}), "≥8 s")
        self.assertEqual(display({"238": dict(t90=7.4)}), "7,40 s")
        self.assertIn("Sin cifra", display({"route238": "insuficiente"}))

    def test_fp(self):
        row = dict(start=2, T=8, key=1, clock=dict(onset=2, t90=7.99, at=9.99))
        self.assertTrue(compare(row, "clock")[1])
        row["clock"]["at"] = 10.0
        self.assertFalse(compare(row, "clock")[1])
        row["T"] = None
        self.assertTrue(compare(row, "clock")[1])

    def test_abstentions(self):
        rows = [
            dict(T=3, key=i, start=0, clock=dict(onset=0, t90=t, at=4) if t else None)
            for i, t in enumerate([3.5, None, 3.49, 4])
        ]
        r = summary(rows, "clock")
        self.assertEqual(
            (r["valid"], r["hit"], r["large"], r["coverage"]), (3, 1, 1, 0.75)
        )


if __name__ == "__main__":
    unittest.main()
