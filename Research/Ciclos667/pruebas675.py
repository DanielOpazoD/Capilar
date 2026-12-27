import csv
import unittest
from pathlib import Path

import numpy as np
from banco630 import field

from deriva675 import CAMERAS, pairs
from escala675 import LEVELS, changes, expose, measures

HERE = Path(__file__).resolve().parent


class Deriva675(unittest.TestCase):
    def test_link_by_family(self):
        f = np.tile(np.repeat([11, 12], 8), 3)
        t = np.tile([6.5, *([np.inf] * 6), 9.0], 6)
        c = np.repeat(CAMERAS, 16)
        val = np.full(len(f), np.nan)
        val[[0, 1, 7, 32 + 8]] = 6.75
        data = f, f.astype(str), c, t, val, val.copy()
        shuffled = np.random.default_rng(675).permutation(len(f))
        linked = pairs(tuple(x[shuffled] for x in data))
        np.testing.assert_equal(linked[0], [11, 12])
        np.testing.assert_equal(np.isfinite(linked[4]), [[1, 0, 0], [0, 0, 1]])
        np.testing.assert_equal(linked[5], [[1, 0, 0], [0, 0, 0]])
        np.testing.assert_equal(linked[6], linked[5])
        with self.assertRaises(ValueError):
            pairs(tuple(x[:-1] for x in data))
        t[16] += 0.1
        with self.assertRaises(ValueError):
            pairs(data)

    def test_change_in_scale_only(self):
        gain, meta = field(18300002)
        data = np.ones((8, 121, 21, 3), dtype=np.float32)
        levels = [expose(data, gain, meta["escala"], x) for x in LEVELS]
        np.testing.assert_equal(data, 1)
        np.testing.assert_equal(levels[0], data)
        for value, level in zip(levels[1:], LEVELS[1:], strict=True):
            np.testing.assert_equal(value[:, :21], data[:, :21])
            np.testing.assert_allclose(
                (value - data) / level,
                (levels[-1] - data) / LEVELS[-1],
                atol=1e-6,
            )

    def test_identity_not_only_totals(self):
        masks = np.zeros((2, 4, 8), dtype=bool)
        masks[0, 0, [0, 1, 7]] = True
        masks[1, 1, [0, 2, 7]] = True
        result = list(measures(masks))[1]
        for key in [
            "cifras",
            "perdidas",
            "ganadas",
            "fp",
            "fpNuevos",
            "fpRetirados",
            "anticipadasNuevas",
            "anticipadasRetiradas",
        ]:
            self.assertEqual(result[key], 1, key)

    def test_saved_tables(self):
        with (HERE / "Deriva675.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            both, lost, new, neither = [
                int(row[k]) for k in ["ambas", "perdidas", "ganadas", "ninguna"]
            ]
            self.assertEqual(int(row["base"]), both + lost)
            self.assertEqual(int(row["otra"]), both + new)
            self.assertEqual(int(row["familias"]), both + lost + new + neither)
        with (HERE / "Escala675.csv").open() as stream:
            values = list(csv.DictReader(stream))
        totals = [a for a in values if a["grupo"] == "total"]
        self.assertEqual([float(r["escala"]) for r in totals], list(LEVELS))
        self.assertEqual(sum(int(r["familias"]) * 8 for r in totals), 16384)
        for r in values:
            if float(r["escala"]) == 0:
                base = r
            self.assertEqual(base["grupo"], r["grupo"])
            self.assertEqual(int(r["controles"]), 6 * int(r["familias"]))
            for k, up, down in [
                ("cifras", "ganadas", "perdidas"),
                ("fp", "fpNuevos", "fpRetirados"),
                ("anticipadas", "anticipadasNuevas", "anticipadasRetiradas"),
            ]:
                self.assertEqual(int(r[k]), int(base[k]) + int(r[up]) - int(r[down]))

    def test_replay_from_mask(self):
        with np.load(HERE / "Mascara675.npz", allow_pickle=False) as values:
            a = values["mask"]
            rows = changes(values["f"], values["origin"], values["profiles"], a)
            expected = [{k: str(v) for k, v in row.items()} for row in rows]
        with (HERE / "Controles675.csv").open() as stream:
            self.assertEqual(list(csv.DictReader(stream)), expected)
        with (HERE / "Escala675.csv").open() as stream:
            summary = [r for r in csv.DictReader(stream) if r["grupo"] == "total"]
        for row, saved in zip(measures(a), summary, strict=True):
            for k, v in row.items():
                self.assertEqual(str(v), saved[k], k)
