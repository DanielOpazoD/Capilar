"""Pruebas con predicciones construidas. Ningún peso ni video de evaluación."""

import json
import unittest

import numpy as np

import diagnostico430 as diag

NAMES = ("base426", "frontera", "compresion", "ambos", "conjunto")


def fixture():
    # Cuatro escenas por mano y dos cinéticas por escena.
    pair = np.arange(288).reshape(48, 2, 3).transpose(0, 2, 1).reshape(144, 2)
    d = {
        "seed": np.repeat(diag.HANDS, 24),
        "T": np.tile(diag.TIMES, 96),
        "trios": np.arange(288).reshape(96, 3),
        "formas": pair,
        "valid": np.ones(288, bool),
        "double": np.tile(np.repeat([False, True], 3), 48),
        "X": np.zeros((288, 38, 124), np.float32),
    }
    for k in ("motion", "crf", "light", "glove", "contrast", "start"):
        d[k] = np.repeat(np.arange(48), 6)
    return d


class Diagnostic(unittest.TestCase):
    def test_shape_and_speed(self):
        d = fixture()
        diag.check(d)
        med = d["T"] + d["double"] * 0.5
        row, stats = diag.summarize(d, med)
        self.assertEqual(row["mae"], 0.25)
        self.assertEqual(row["formaBias"], 0.5)
        self.assertEqual(row["forma"]["n"], 144)
        self.assertEqual(row["forma"]["porT"]["8.5"]["n"], 48)
        self.assertEqual(row["formaDeltaAbs"], 0)
        shifted = med + np.repeat(np.arange(96), 3) * 15
        relative, changes = diag.summarize(d, shifted, relative=True)
        self.assertEqual(relative["ordered"], 96)
        self.assertEqual(relative["ic95"]["delta"], [2, 2])
        self.assertEqual(relative["maeDelta"], 0)
        for k in changes:
            np.testing.assert_array_equal(changes[k], stats[k])
        for k in ("mae", "mae85", "predictions", "means", "forma", "formaMAE"):
            self.assertNotIn(k, relative)

    def test_anchored(self):
        d = fixture()
        old = [{"conjunto": {"median": t + 0.25, "speed": 2 * t}} for t in d["T"]]
        new = [
            {
                k: {"median": t + i / 8, "speed": t - 7, "anchored": t}
                for i, k in enumerate(NAMES, 1)
            }
            for t in d["T"]
        ]
        results = diag.evaluate(d, old, new, NAMES)
        self.assertEqual(tuple(results), ("418", *NAMES))
        json.dumps(results, allow_nan=False)
        for i, k in enumerate(NAMES, 1):
            row = results[k]
            self.assertEqual(row["speed"]["vs418Speed"]["maeDelta"]["change"], -2)
            self.assertEqual(row["speed"]["vs418"]["maeDelta"]["change"], 0)
            anchored = row["anchored"]
            self.assertEqual(anchored["mae"], 0)
            for key in ("delta", "ordered", "formaDelta", "maeDelta", "maeStep"):
                self.assertEqual(anchored[key], row["speed"][key])
            self.assertEqual(anchored["means"], diag.TIMES.tolist())
            self.assertEqual(anchored["vs418"]["mae"]["ic95"], [-0.25, -0.25])
            self.assertEqual(anchored["vsMedian"]["mae"]["ic95"], [-i / 8, -i / 8])
            self.assertEqual(anchored["vsMedian"]["bias85"]["change"], -i / 8)
            self.assertEqual(anchored["vsMedian"]["maeDelta"]["change"], 0)

    def test_pairing_and_invalid_values(self):
        for key, value in (("seed", 1), ("valid", False), ("T", 2.5), ("motion", -1)):
            d = fixture()
            d[key][1] = value
            with self.assertRaises(AssertionError):
                diag.check(d)
        d = fixture()
        d["formas"][2, :] = d["formas"][2, ::-1]
        with self.assertRaises(AssertionError):
            diag.check(d)
        with self.assertRaises(AssertionError):
            diag.summarize(fixture(), np.full(288, np.nan))

    def test_hand_resampling(self):
        d = fixture()
        p = d["T"] + np.repeat(np.arange(12), 24)
        _, stats = diag.summarize(d, p)
        np.testing.assert_array_equal(stats["mae"], np.arange(12))
        interval = diag.ci(stats["mae"])
        self.assertLess(interval[0], 5.5)
        self.assertGreater(interval[1], 5.5)
        self.assertEqual(diag.compare(stats, stats)["mae"]["ic95"], [0, 0])


if __name__ == "__main__":
    unittest.main()
