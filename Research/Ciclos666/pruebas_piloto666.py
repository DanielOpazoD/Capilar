"""Controles del piloto de tiempo hasta el cruce e intervención óptica."""

import csv
import unittest
from pathlib import Path

import numpy as np
import torch
from objetivo608 import family

import intervencion666 as opt
import supervivencia666 as surv

HERE = Path(__file__).resolve().parent


class Survival(unittest.TestCase):
    def test_censored_likelihood(self):
        # Sin evento observado, repartir masa entre posterior y sin cruce
        # mantiene tanto la supervivencia como el error hasta 10 s.
        a = torch.zeros(2, 102)
        a[0, -2:] = torch.tensor([1.0, 2.0])
        a[1, -2:] = torch.tensor([2.0, 1.0])

        def loss(row, value):
            return surv.survival_loss(a[row : row + 1], torch.tensor([value])).item()

        self.assertAlmostEqual(loss(0, -1), loss(1, -1), places=6)
        self.assertLess(loss(0, 101), loss(1, 101))

    def test_labels(self):
        labels = surv.labels(
            {
                "y": np.array([0.01, 8.0, 8.1, 10.0, 0.0, 0.0]),
                "control": np.array([False] * 5 + [True]),
            }
        )
        np.testing.assert_equal(labels, [0, 79, 80, 99, -1, 101])

    def test_bounds(self):
        arr = np.zeros((3, 102))
        arr[0, 0] = 1.0
        arr[1, 79] = 1.0
        arr[2, 80] = 1.0
        t, s = surv.read(arr)
        np.testing.assert_allclose(t[:2], [0.05, 7.95])
        np.testing.assert_allclose(s, [1.0, 1.0, 0.0])
        self.assertTrue((t <= 8).all())

    def test_calibrate(self):
        d = {
            "baseline": np.array([np.nan, 2.0, np.nan, np.nan]),
            "arrive": np.array([True, False, False, False]),
            "control": np.array([False, True, True, False]),
            "late": np.array([False, False, False, True]),
        }
        s = np.array([0.99, 0.97, 0.70, 0.70])
        self.assertEqual(surv.calibrate(d, s), {"ampliar": 0.7, "sustituir": 0.7})

    def test_arms(self):
        with (HERE / "Supervivencia666.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 18)
        for r in rows:
            self.assertEqual(int(r["llegadas"]), 4608)
            self.assertEqual(int(r["lentas"]), 2880)
            if r["regla"] == "ampliar":
                self.assertEqual(int(r["perdidasLentas"]), 0)
                if r["serie"] == "calibracion":
                    self.assertEqual(
                        int(r["fpNuevos"]) + int(r["anticipacionesNuevas"]), 0
                    )

    def test_weights(self):
        for arm in surv.INPUTS:
            m, scale, nets = surv.restore(HERE / f"pesos/pesos_{arm}.npz", arm)
            self.assertTrue(np.isfinite(scale).all())
            for net in nets:
                self.assertEqual(net(torch.zeros(1, len(m))).shape, (1, 102))


class Probe(unittest.TestCase):
    def test_no_leak_between_windows(self):
        x = np.zeros((1, 121, 2, 3))
        x[:, 20:] = 1.0
        y = opt.interpolate(x)
        np.testing.assert_equal(y[:, :20], 0)
        np.testing.assert_equal(y[:, 20:], 1)

    def test_shared(self):
        scenes, ideal = family("596", opt.FIRST)
        for key, camera in opt.optical(scenes, ideal, opt.FIRST):
            np.testing.assert_array_equal(camera[0, :, [0, 3]], camera[1, :, [0, 3]])
            if key == "comun":
                np.testing.assert_array_equal(camera[0], camera[1])
                np.testing.assert_array_equal(camera[0], camera[2])
            elif key == "independiente":
                self.assertFalse(np.array_equal(camera[0], camera[1]))

    def test_test_engine_excluded(self):
        with self.assertRaises(ValueError):
            opt.calibrate([("596",)])
        with (HERE / "Intervencion666.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 60)
        for r in rows:
            if r["condicion"] == "comun":
                self.assertEqual(int(r["tripletes_resueltos"]), 0)
                self.assertEqual(r["fechadas"], r["fp_mixta"])
                self.assertEqual(r["fechadas"], r["anticipaciones"])
