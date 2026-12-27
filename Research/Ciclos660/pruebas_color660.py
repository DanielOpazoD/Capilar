"""Controles de independencia, supervisión y transparencia para la fusión cromática."""

import json
import unittest
from unittest.mock import patch

import numpy as np
import torch
from datos602 import generate

import auditar_color660 as audit
import color660 as c
import entrenar660 as train


class Fusion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        _, sample = generate(("general", 395608))
        cls.records = tuple(sample[k] for k in ("z", "q", "pos"))
        cls.old, cls.new = train.networks(cls.records, "cpu")
        cls.args = (cls.old, cls.new, *cls.records)

    def test_registered(self):
        meta = json.loads(c.WEIGHTS.read_bytes())
        self.assertEqual(
            meta["banks"],
            [
                split + camera
                for split in ("e658", "f658")
                for camera in ("base", "tono", "deriva")
            ],
        )
        self.assertEqual(meta["origin"], "general")
        self.assertEqual(meta["n"], 36864)
        self.assertEqual(len(c.FIELDS), len(set(c.FIELDS)))
        self.assertEqual(len(c.trees()), len(c.KNOTS))
        for k in (
            "g659base",
            "h659tono",
            "e664base",
            "f664deriva",
            "g665tono",
            "h665base",
        ):
            with self.assertRaises(ValueError):
                train.training_data(k, "cpu")

    def test_independent(self):
        m, w, x = c.combine(*self.args)
        self.assertEqual(m.shape, self.old.shape)
        self.assertEqual(x.shape, (8, len(c.FIELDS)))
        self.assertTrue(np.all((w >= 0) & (w <= 1)))
        subset = [5, 2, 2, 6, 1]
        for ix in ([6], subset):
            a = c.combine(*(v[ix] for v in self.args))
            for output, full in zip(a, (m, w, x), strict=True):
                np.testing.assert_allclose(output, full[ix], rtol=0, atol=1e-11)

    def test_detail(self):
        m, w, x = c.combine(*self.args)
        old = self.old.astype(float)
        new = self.new.astype(float)
        mean = m.mean(2, keepdims=True)
        np.testing.assert_allclose(
            m - mean, old - old.mean(2, keepdims=True), atol=1e-12
        )
        np.testing.assert_allclose(
            mean[:, :, 0],
            (1 - w[:, None, None]) * old.mean(2) + w[:, None, None] * new.mean(2),
            atol=1e-12,
        )
        np.testing.assert_allclose(x[:, c.FIELDS.index("weight")], w)
        self.assertTrue(np.all(x[:, c.FIELDS.index("predictedGain")] >= -1e-14))
        same, _, _ = c.combine(old, old, *self.records)
        np.testing.assert_allclose(same, old, atol=1e-12)

    def test_inverse(self):
        raw = np.array([[1] * 5, [-1] * 5, [1, -1, 0.5, -0.5, 0], [0] * 5], float)
        w, sorted_slopes, gain = c.inverse(raw)
        np.testing.assert_allclose(w, [0, 1, 0.5, 0])
        np.testing.assert_allclose(gain, [0, 1, 0.25, 0])
        self.assertTrue(np.all(np.diff(sorted_slopes, axis=1) >= 0))
        with self.assertRaises(ValueError):
            c.inverse(np.full((1, 5), np.nan))

    def test_slope(self):
        old = self.old.astype(float)
        delta = self.new.mean(2) - self.old.mean(2)
        target = old + 0.375 * delta[:, :, None, :]
        grad, mass = train.slopes(old, target, delta)
        self.assertTrue((mass > 0).all())
        np.testing.assert_allclose(grad[:, :2], -1, atol=1e-6)
        np.testing.assert_allclose(grad[:, 2:], 1, atol=1e-6)
        grad, mass = train.slopes(old, target, np.zeros_like(delta))
        self.assertFalse(grad.any())
        self.assertFalse(mass.any())

    def test_sensor(self):
        old, new, z, q, pos = [a.copy() for a in self.args]
        pos[:] = np.nan
        _, _, x = c.combine(old, new, z, q, pos)
        self.assertTrue(np.isfinite(x).all())
        self.assertFalse(x[:, c.FIELDS.index("poseSeen")].any())
        with self.assertRaises(ValueError):
            c.combine(old, new, z[:1], q, pos)
        q[3, 4, 1] = np.nan
        with self.assertRaises(ValueError):
            c.combine(old, new, z, q, pos)

    def test_audit(self):
        # El tamaño de muestra sigue contando por familia aunque se apilen ocho causas.
        x = np.zeros((3, 8, 3, 3, 3))
        x[:, 0, 2, :, :] = 2
        out = list(audit.summarize("ejemplo", "conjunto", x, np.ones((3, 8)) * 0.5))
        r = next(a for a in out if a["caso"] == "todas" and a["ventanaS"] == "0-10")
        self.assertEqual(r["familias"], 3)
        self.assertEqual(r["peso654"], 0.5)
        self.assertEqual(r["deltaSitio609"], 0.25)
        self.assertEqual(r["deltaSitio609Inf95"], 0.25)
        with self.assertRaises(ValueError):
            list(audit.summarize("ejemplo", "conjunto", x[:1], np.ones((1, 8))))

    def test_displayed_values(self):
        import luz665

        report = luz665.payload()
        self.assertEqual(report["seed"], 11350003)
        self.assertEqual(len(report["weight"]), 3)
        series = []
        for name in ("old", "regional", "hybrid", "truth"):
            chart = np.asarray(report[name])
            self.assertEqual(chart.shape, (3, 101, 14, 3))
            series.append(22 * np.log1p(chart / 100))
        old, new, hybrid, truth = series
        w = np.asarray(report["weight"])[:, None, None]
        np.testing.assert_allclose(
            hybrid[:, :, 13], (1 - w) * old[:, :, 13] + w * new[:, :, 13], atol=4e-6
        )
        np.testing.assert_array_equal(truth[2], 0.0)
        self.assertIn("/*DATOS*/", luz665.template())

    def test_sealed(self):
        with (
            patch.object(audit.b, "WORK", self._missing_path()),
            patch.object(audit, "collect", side_effect=AssertionError),
            self.assertRaises(ValueError),
        ):
            audit.run(["664"], "cpu")

    @staticmethod
    def _missing_path():
        return c.WEIGHTS / "no_es_directorio"


if __name__ == "__main__":
    unittest.main()
