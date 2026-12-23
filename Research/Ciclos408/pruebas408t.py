"""Integridad del diseño y de la extracción de velocidades emparejadas."""

import unittest
from collections import Counter

import numpy as np

from trios408 import ROOT, SEEDS, indices, rows, schedule


class Design(unittest.TestCase):
    def test_schedule(self):
        plans = [schedule(s) for s in SEEDS]
        self.assertEqual(Counter(j for _, j in plans), {0: 8, 1: 8, 2: 8})
        ts = np.array([t for t, _ in plans])
        np.testing.assert_allclose(ts * 30, np.round(ts * 30))
        self.assertTrue(np.all(np.diff(ts, axis=1) > 0))
        self.assertTrue((ts[:, 0] >= 5.5).all() and (ts[:, -1] <= 8.5).all())
        self.assertTrue((ts[:, 1] < 8).all() and (ts[:, 2] >= 8).all())

    def test_partial_and_shuffled(self):
        def example(t, light="estable"):
            return {
                "T": t,
                "seed": 1,
                "motion": 0,
                "family": "hill",
                "light": light,
                "crf": 18,
            }

        rr = [example(t) for t in (7, 6, None)]
        rr += [example(8, "descenso")]
        self.assertEqual(indices(rr).shape, (0, 3))
        rr += [example(8)]
        np.testing.assert_array_equal(indices(rr), [[1, 0, 4]])


@unittest.skipUnless((ROOT / "trios408.npz").exists(), "Requiere la generación local")
class Bank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = dict(np.load(ROOT / "trios408.npz", allow_pickle=False))
        cls.rr = rows()

    def test_sources(self):
        self.assertEqual(len(self.rr), 768)
        self.assertEqual(
            Counter(r["case"] for r in self.rr), {"llega": 576, "detenida": 192}
        )
        for k, n in [("raw", 4), ("feed", 2), ("prefix", 32)]:
            cnt = Counter(r[k] for r in self.rr)
            self.assertEqual(set(cnt.values()), {n})
        counts = Counter(r["sha"] for r in self.rr)
        self.assertTrue(all(counts[s] == 1 for s in self.d["sha"]))
        self.assertEqual(set(self.d["seed"]), set(SEEDS))

    def test_split(self):
        import csv
        from pathlib import Path

        from velocidad412 import SEEDS as diagnostic

        self.assertFalse(set(SEEDS) & set(diagnostic))
        self.assertFalse(
            (set(diagnostic) | set(SEEDS))
            & (set(range(30801001, 30801025)) | set(range(30802001, 30802025)))
        )
        seeds = {str(v) for v in SEEDS}
        hashes = {r["sha"] for r in self.rr}
        parent = Path(__file__).resolve().parents[1]
        count = 0
        for first, last in [
            (366, "370"),
            (366, "370R"),
            (372, "376"),
            (378, "382"),
            (384, "388"),
            (390, "394"),
            (396, "400"),
            (402, "406"),
        ]:
            prefix = "Confirmacion" if last.endswith("R") else "Evaluacion"
            file = parent / f"Ciclos{first}" / f"{prefix}{last}.csv"
            with file.open() as stream:
                for row in csv.DictReader(stream):
                    self.assertNotIn(row["seed"], seeds)
                    self.assertNotIn(row["sha"], hashes)
                    count += 1
        self.assertEqual(count, 10664)

    def test_matrices(self):
        d = self.d
        n = len(d["T"])
        self.assertEqual(d["X"].shape, (n, 38, 124))
        self.assertEqual(d["labels"].shape, (n, 42))
        for k in ["X", "labels"]:
            self.assertTrue(np.isfinite(d[k]).all())
            self.assertEqual(d[k].dtype, np.dtype("float32"))
        self.assertTrue(d["valid"].all())
        np.testing.assert_array_equal(d["T"], d["labels"][:, 0])
        np.testing.assert_array_equal(d["double"], d["labels"][:, 2])
        np.testing.assert_array_equal(d["T"] == 0, d["labels"][:, 1])

    def test_trios(self):
        d = self.d
        tr = d["trios"]
        self.assertTrue(tr.shape[0] > 0 and tr.shape[1] == 3)
        self.assertEqual(tr.size, len(np.unique(tr)))
        self.assertTrue((np.diff(d["T"][tr], axis=1) > 0).all())
        self.assertTrue((d["T"][tr] > 0).all())
        for k in [
            "seed",
            "light",
            "motion",
            "crf",
            "double",
            "start",
            "glove",
            "contrast",
        ]:
            self.assertTrue((d[k][tr] == d[k][tr[:, 0], None]).all(), k)

    def test_stop_pairs(self):
        d = self.d
        match = d["labels"][:, -1].astype(int)
        ii = np.flatnonzero(match >= 0)
        jj = match[ii]
        np.testing.assert_array_equal(match[jj], ii)
        self.assertGreater(len(ii), 0)
        for k in ["seed", "light", "motion", "crf", "double", "slot"]:
            np.testing.assert_array_equal(d[k][ii], d[k][jj])
        self.assertTrue(((d["T"][ii] > 0) != (d["T"][jj] > 0)).all())


if __name__ == "__main__":
    unittest.main()
