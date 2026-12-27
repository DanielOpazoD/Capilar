"""Pruebas del banco óptico en familias temporales ajenas al examen."""

import json
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from adversario618 import adapt
from objetivo608 import family

import optica627 as lab


class OpticalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.start = 8810192
        cls.count = 4
        patcher = patch.multiple(lab, START=cls.start, FAMILIES=cls.count)
        patcher.start()
        cls.addClassCleanup(patcher.stop)
        folder = tempfile.TemporaryDirectory()
        cls.work = folder.name
        cls.addClassCleanup(folder.cleanup)
        lab.generate(cls.work)
        cls.obs = [lab.observations(k, cls.work) for k in lab.CAMERAS]
        cls.labels = [lab.labels(k, cls.work) for k in lab.CAMERAS]
        cls.truth = [x["y"] for x in cls.labels]

    def test_camera_inputs(self):
        for obs in self.obs:
            self.assertEqual(set(obs), {"z", "q", "pos"})
            for key, shape in (
                ("z", (121, 21, 3)),
                ("q", (121, 21)),
                ("pos", (121, 2)),
            ):
                self.assertEqual(obs[key].shape, (8 * self.count, *shape))
                self.assertEqual(obs[key].dtype, np.float32)
        for k in ("q", "pos"):
            np.testing.assert_array_equal(self.obs[0][k], self.obs[1][k])
        a, b = (obs["z"] for obs in self.obs)
        np.testing.assert_array_equal(a[:, :21], b[:, :21])
        self.assertGreater(np.abs(a[:, 21:] - b[:, 21:]).max(), 0)

    def test_sign_central_patches_and_retirement(self):
        rows, clean = family("602", self.start)
        original = np.stack([r[3] for r in rows])
        adapted = adapt(original, self.start)
        for camera, raw in enumerate((original, adapted)):
            np.testing.assert_array_equal(self.obs[camera]["z"][:8], raw.astype("f"))
            y = self.truth[camera][:8]
            np.testing.assert_array_equal(y[:, :, 0], clean[:, :, :, 0].mean(2))
            np.testing.assert_allclose(y.sum(2), raw[:, 20:, :13, 0].mean(2), atol=1e-7)
            np.testing.assert_array_equal(y[2:6, :, 0], 0)
            self.assertLess(y[0, 0, 0], 0)
        np.testing.assert_array_equal(self.truth[0][:, :, 2], 0)
        np.testing.assert_array_equal(self.truth[0][:, :, :2], self.truth[1][:, :, :2])
        np.testing.assert_allclose(
            self.truth[1][:8, :, 2],
            (adapted - original)[:, 20:, :13, 0].mean(2),
            atol=1e-7,
        )

    def test_perfect_and_trivial(self):
        report = lab.evaluate(*self.truth, self.work)
        self.assertEqual(report["pares"], 8 * self.count)
        self.assertEqual(report["familias"], self.count)
        self.assertEqual(report["subgrupos"]["mixta"]["pares"], self.count)
        for camera in lab.CAMERAS:
            self.assertEqual(sum(report["modelo"][camera]["mae"].values()), 0)
            self.assertGreater(report["trivial"][camera]["mae"]["tejido"], 0)
            self.assertLess(report["trivial"][camera]["maeCierre"], 1e-10)
        self.assertEqual(sum(report["modelo"]["cambio"]["maeCambio"].values()), 0)
        raw = [lab.trivial(obs["z"]) for obs in self.obs]
        check = lab.evaluate(*raw, self.work)
        self.assertEqual(check["trivial"], check["modelo"])
        self.assertEqual(check["ic95Pareado"]["adaptadaMenosTrivial"]["tejido"], [0, 0])
        json.dumps(report, allow_nan=False)

    def test_equal_mae_can_hide_a_change(self):
        # El cierre exacto y la misma MAE no garantizan separación correcta.
        shift = np.array([0.1, -0.1, 0])
        score = lab.evaluate(self.truth[0] + shift, self.truth[1] - shift, self.work)
        delta = score["modelo"]["cambio"]
        self.assertAlmostEqual(delta["deltaMae"]["tejido"], 0)
        self.assertAlmostEqual(delta["maeCambio"]["tejido"], 0.2)
        self.assertAlmostEqual(score["modelo"]["adaptada"]["maeCierre"], 0)
        self.assertAlmostEqual(score["modelo"]["normal"]["sesgo"]["entorno"], -0.1)

    def test_missing_predictions_cannot_disappear(self):
        a, b = self.truth
        broken = b.copy()
        broken[-1, -1, 1] = np.nan
        for invalid in (broken, b[:-1], b[:, :100], b[:, :, :2]):
            with self.assertRaises(ValueError):
                lab.evaluate(a, invalid, self.work)

    def test_illustrations(self):
        data = lab.examples([0, f"{self.start}.6"], *self.truth, self.work)
        self.assertEqual([s["caso"] for s in data], ["llega", "mixta"])
        self.assertIsNone(data[1]["T90"])
        self.assertEqual(len(data[0]["adaptada"]["objetivo"]), 101)
        json.dumps(data, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
