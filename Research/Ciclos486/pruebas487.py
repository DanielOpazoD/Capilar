"""Ejercicios sintéticos sin cámaras, pesos neuronales ni etiquetas de 484."""

import json
import unittest

import numpy as np
from estabilidad487 import TIMES, _cross, _panels, predict


def mesh(t=7.6, floor=0.0, hill=False):
    y = 1 / (1 + 9 * (TIMES / t) ** 2.4) if hill else 10 ** (-TIMES / t)
    y = np.maximum(y, floor)
    return dict(
        times=TIMES.tolist(),
        zones=[
            dict(
                id=i,
                xy=[(i % 4) * 5, (i // 4) * 5],
                strength=(10 + i) * y[0],
                curve=(y / y[0]).tolist(),
            )
            for i in range(16)
        ],
    )


class Tests(unittest.TestCase):
    def test_sector_partition(self):
        xy = np.array([z["xy"] for z in mesh()["zones"]])
        for n in (9, 13, 16):
            p = _panels(xy[:n])
            self.assertTrue(p[0].all())
            self.assertTrue((p[1:].sum(0) == 3).all())

    def test_boundary(self):
        for t in (7.5, 7.9, 8, 8.4, 8.5):
            q = predict(mesh(t, hill=True))
            self.assertEqual(q["kept"], 4)
            self.assertTrue(q["stable"])
            self.assertAlmostEqual(q["time"], t, delta=0.10)
            self.assertEqual(q["time"] >= 8, t >= 8)
            self.assertEqual(q["flips"], 0)
            self.assertEqual(q["crossFlips"], 0)
            self.assertLess(q["crossShift"], 1e-9)
            json.dumps(q, allow_nan=False)

    def test_uncertain_side(self):
        q = predict(mesh(7.9))
        self.assertLess(q["crossing"], 8)
        self.assertGreaterEqual(q["forecast"], 8)
        self.assertIsNone(q["time"])

    def test_stops(self):
        for t in (3, 7.5, 8.25, 8.5):
            for threshold in (0.11, 0.105):
                for hill in (True, False):
                    q = predict(mesh(t, threshold, hill))
                    self.assertIsNotNone(q["forecast"])
                    self.assertIsNone(q["time"])

    def test_first_crossing_preserved(self):
        s = mesh(6)
        a = predict(s)
        for z in s["zones"]:
            z["curve"][16] = 0.23
        b = predict(s)
        self.assertEqual(a["prefix"], b["prefix"])
        self.assertEqual(a["gain"], b["gain"])
        self.assertEqual(a["crossing"], b["crossing"])
        self.assertLess(b["rebound"], 0)
        self.assertGreater(b["overshoot"], 0.01)
        self.assertEqual(b["reversals"], 4)
        self.assertTrue(b["veto"])
        self.assertIsNone(b["time"])

    def test_retrospective_second(self):
        early = np.r_[np.full(16, 0.2), 0.1, 0.09, 0.08]
        self.assertEqual(_cross(early)[:2], (8.5, True))
        late = np.r_[np.full(17, 0.2), 0.1, 0.09]
        self.assertEqual(_cross(late)[:2], (9.0, False))
        bad = np.r_[np.full(16, 0.2), 0.1, 0.105, 0.08]
        self.assertEqual(_cross(bad)[:2], (8.5, False))

    def test_censor(self):
        q = predict(mesh(9))
        self.assertIsNotNone(q["crossing"])
        self.assertIsNone(q["time"])
        self.assertFalse(q["sustained"])
        self.assertFalse(q["veto"])

    def test_exclude_missing_cell(self):
        s = mesh()
        s["zones"][0]["curve"][5] = None
        a = predict(s)
        s["zones"][0]["curve"][-1] = 2
        b = predict(s)
        self.assertEqual(a, b)
        self.assertEqual(a["first"], 15)

    def test_missing_terminal(self):
        s = mesh()
        for z in s["zones"]:
            z["curve"][-1] = None
        a = predict(s)
        self.assertIsNone(a["time"])
        self.assertFalse(a["veto"])

    def test_sector_disturbance(self):
        s = mesh(7.8, hill=True)
        slow = mesh(9.8, hill=True)
        # El cuadrante con mayor contraste inicial recibe más peso.
        for i in (10, 11, 14, 15):
            s["zones"][i] = slow["zones"][i]
        q = predict(s)
        self.assertGreater(q["flips"] + q["crossFlips"], 0)
        self.assertIsNone(q["time"])

    def test_no_duplicates(self):
        s = mesh()
        s["zones"][1]["xy"] = s["zones"][0]["xy"]
        for bad in (None, s, dict(s, times=[0]), dict(s, zones=[s["zones"][0]] * 10)):
            a = predict(bad)
            self.assertIsNone(a["time"])
            self.assertFalse(a["veto"])
            json.dumps(a, allow_nan=False)

    def test_no_labels(self):
        s = mesh()
        self.assertEqual(
            predict(s),
            predict(dict(s, T=5, case="nula", seed=10, limit=0.9), dict(T=10)),
        )


if __name__ == "__main__":
    unittest.main()
