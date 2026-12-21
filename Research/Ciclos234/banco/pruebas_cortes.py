"""Invariantes de la comparación. No se accede a clips del examen."""

import unittest

import numpy as np

from cortes239 import compare_pair, diff
from resumen_cortes import tabulate


def record(values, start=1.0):
    raw = np.zeros((len(values) + 1, 150, 4), dtype=np.float16)
    raw[1:, :127, 1] = np.asarray(values)[:, None]
    return {"n": len(values), "raw": raw, "reason": "ok", "start": start}


class TestComparison(unittest.TestCase):
    def test_only_closed_windows(self):
        a, b = record([1, 2]), record([1, 2, 3])
        self.assertTrue(diff(a, b)["equal"])
        b["raw"][2, -1, 3] = 1
        r = diff(a, b)
        self.assertFalse(r["equal"])
        self.assertEqual((r["rest"], r["skin"], r["changed"]), (0, 0, 1))

    def test_requires_same_sign(self):
        b = record([0, 0, 0])
        for v in ([0, 1, 0], [1, -1, 0], [2, -3, 1]):
            self.assertEqual(compare_pair(record(v), b)["sustained"], 0)
        for v in ([0, -1, -2], [2, 1, 0]):
            self.assertEqual(compare_pair(record(v), b)["sustained"], 1)

    def test_missing_and_misaligned(self):
        a, b, c = record([1, 2]), record([1, 2], 2), record([])
        rows = [compare_pair(a, v) for v in [a, b, c]] + [diff(c, a), diff(c, c)]
        self.assertEqual(
            [p.get("sustained") for p in rows], [0, None, None, None, None]
        )
        r = tabulate(rows)
        self.assertEqual(r["both"], 2)
        for key in (
            "neither",
            "firstOnly",
            "secondOnly",
            "differentOnsets",
            "aligned",
            "equalCommon",
        ):
            self.assertEqual(r[key], 1)


if __name__ == "__main__":
    unittest.main()
