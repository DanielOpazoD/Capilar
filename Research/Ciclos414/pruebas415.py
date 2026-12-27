"""Integridad del diseño y de la extracción de velocidades emparejadas."""

import unittest
from collections import Counter

import numpy as np

from trios415 import ROOT, SEEDS, indices, rows, same_time_pairs, schedule


class Design(unittest.TestCase):
    def test_schedule(self):
        plans = [schedule(s) for s in SEEDS]
        self.assertEqual(Counter(j for _, j in plans), {0: 8, 1: 8, 2: 8})
        ts = np.array([t for t, _ in plans])
        np.testing.assert_allclose(ts * 30, np.round(ts * 30))
        self.assertTrue(np.all(np.diff(ts, axis=1) > 0))
        self.assertTrue((ts[:, 0] >= 4.5).all() and (ts[:, -1] <= 8.7).all())
        self.assertTrue((ts[:, 0] < 6.7).all() and (ts[:, 2] >= 8).all())
        self.assertTrue((ts[:, 1] >= 6.7).all() and (ts[:, 1] <= 7.9).all())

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
        self.assertEqual(same_time_pairs(rr).shape, (0, 2))
        rr.insert(0, dict(example(7), family="doble"))
        rr.append(dict(example(8, "descenso"), family="doble"))
        np.testing.assert_array_equal(same_time_pairs(rr), [[1, 0], [4, 6]])
        with self.assertRaises(AssertionError):
            same_time_pairs(rr + [example(8)])


@unittest.skipUnless((ROOT / "trios415.npz").exists(), "Requiere la generación local")
class Bank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = dict(np.load(ROOT / "trios415.npz", allow_pickle=False))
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

        self.assertFalse(
            set(SEEDS)
            & (set(range(30901001, 30901025)) | set(range(30902001, 30902025)))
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
            (408, "412"),
        ]:
            prefix = "Confirmacion" if last.endswith("R") else "Evaluacion"
            file = parent / f"Ciclos{first}" / f"{prefix}{last}.csv"
            with file.open() as stream:
                for row in csv.DictReader(stream):
                    self.assertNotIn(row["seed"], seeds)
                    self.assertNotIn(row["sha"], hashes)
                    count += 1
        self.assertEqual(count, 11624)
        import json

        for suffix in ("trios", "velocidad"):
            root = ROOT.parents[1] / "ciclos408" / suffix / "meta"
            if root.exists():
                for f in root.glob("*.json"):
                    for r in json.loads(f.read_text()):
                        self.assertNotIn(str(r["seed"]), seeds)
                        self.assertNotIn(r["sha"], hashes)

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

    def test_shape_pairs(self):
        d = self.d
        pairs = d["formas"]
        self.assertEqual(pairs.dtype, np.dtype("int64"))
        self.assertEqual(pairs.shape[1], 2)
        self.assertGreater(len(pairs), 0)
        self.assertEqual(len(np.unique(pairs)), pairs.size)
        hill, doble = pairs.T
        self.assertFalse(d["double"][hill].any())
        self.assertTrue(d["double"][doble].all())
        self.assertTrue((d["T"][hill] > 0).all())
        for k in (
            "seed",
            "T",
            "slot",
            "light",
            "motion",
            "crf",
            "start",
            "contrast",
            "glove",
        ):
            np.testing.assert_array_equal(d[k][hill], d[k][doble])
        self.assertTrue((d["sha"][hill] != d["sha"][doble]).all())
        self.assertTrue(
            (
                np.max(abs(d["labels"][hill, 3:41] - d["labels"][doble, 3:41]), axis=1)
                > 0.001
            ).all()
        )
        self.assertTrue(
            (np.max(abs(d["X"][hill] - d["X"][doble]), axis=(1, 2)) > 1e-5).all()
        )

    def test_complete_shape_trios(self):
        d = self.d
        triplets = set(map(tuple, d["trios"]))
        mates = dict(d["formas"])
        common = [row for row in triplets if all(i in mates for i in row)]
        self.assertGreater(len(common), 0)
        for row in common:
            self.assertIn(tuple(mates[i] for i in row), triplets)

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


DIAG = ROOT.parent / "velocidad/velocidad418.npz"


@unittest.skipUnless(DIAG.exists(), "Requiere el diagnóstico independiente")
class Diagnostic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = dict(np.load(DIAG, allow_pickle=False))

    def test_distinct(self):
        d = self.d
        self.assertEqual(set(d["seed"]), set(range(30904001, 30904013)))
        self.assertEqual(len(set(d["sha"])), 288)
        self.assertEqual(d["X"].shape, (288, 38, 124))
        self.assertTrue(np.isfinite(d["X"]).all())
        np.testing.assert_array_equal(d["valid"], d["origin"] >= 0)
        self.assertFalse(set(d["seed"]) & set(SEEDS))
        self.assertFalse(set(d["seed"]) & set(range(30901001, 30901025)))
        self.assertFalse(set(d["seed"]) & set(range(30902001, 30902025)))

    def test_pairs(self):
        d = self.d
        tr = d["trios"]
        pairs = d["formas"]
        self.assertEqual(tr.shape, (96, 3))
        self.assertEqual(pairs.shape, (144, 2))
        for a in [tr, pairs]:
            self.assertEqual(a.dtype, np.dtype("int64"))
            np.testing.assert_array_equal(np.sort(a.ravel()), np.arange(288))
            for k in ["seed", "motion", "crf", "light", "glove", "start", "contrast"]:
                self.assertTrue((d[k][a] == d[k][a[:, 0], None]).all(), k)
        self.assertTrue((d["T"][tr] == [6.5, 7.5, 8.5]).all())
        self.assertTrue((d["double"][tr] == d["double"][tr[:, 0], None]).all())
        np.testing.assert_array_equal(d["T"][pairs[:, 0]], d["T"][pairs[:, 1]])
        self.assertTrue((d["family"][pairs] == ["hill", "doble"]).all())
        self.assertTrue((d["double"][pairs] == [False, True]).all())


class Parity(unittest.TestCase):
    def compare(self, path, prior):
        old = ROOT.parents[1] / "ciclos408" / prior
        if not (path.is_file() and old.is_file()):
            self.skipTest("Requiere ambas matrices")
        with (
            np.load(path, allow_pickle=False) as new,
            np.load(old, allow_pickle=False) as ref,
        ):
            self.assertEqual(set(new.files), set(ref.files) | {"formas"})
            for k in ref.files:
                self.assertEqual(new[k].dtype, ref[k].dtype, k)
                self.assertEqual(new[k].shape[1:], ref[k].shape[1:], k)

    def test_training(self):
        self.compare(ROOT / "trios415.npz", "trios/trios408.npz")

    def test_diagnostic(self):
        self.compare(DIAG, "velocidad/velocidad412.npz")


class MockDiagnostic(unittest.TestCase):
    def test_contrasts(self):
        from diagnostico418 import HANDS, TIMES, check, compare, summarize

        tr = np.arange(288).reshape(96, 3)
        double = np.tile(np.repeat([False, True], 3), 48)
        d = {
            "seed": np.repeat(HANDS, 24),
            "T": np.tile(TIMES, 96),
            "trios": tr,
            "formas": np.arange(288)
            .reshape(48, 2, 3)
            .transpose(0, 2, 1)
            .reshape(144, 2),
            "valid": np.ones(288, bool),
            "double": double,
            "X": np.zeros((288, 38, 124), np.float32),
        }
        for k in ("motion", "crf", "light", "glove", "contrast", "start"):
            d[k] = np.zeros(288)
        check(d)
        a, ref = summarize(d, d["T"])
        self.assertEqual(a["ordered"], 96)
        self.assertEqual(a["mae"], 0)
        self.assertEqual(a["formaMAE"], 0)
        self.assertEqual(a["ic95"]["delta"], [2, 2])
        p = d["T"] + double * 0.5
        b, stats = summarize(d, p)
        self.assertEqual(b["formaBias"], 0.5)
        self.assertEqual(b["formaDelta"], 0)
        self.assertEqual(compare(stats, ref)["mae"]["ic95"], [0.25, 0.25])
        shifted, _ = summarize(d, p + np.repeat(np.arange(96), 3), relative=True)
        self.assertEqual(shifted["maeDelta"], 0)
        self.assertEqual(shifted["formaDeltaAbs"], 0)
        for k in ["means", "predictions", "mae", "forma", "formaMAE"]:
            self.assertNotIn(k, shifted)
        d["formas"][2, :] = d["formas"][2, ::-1]
        with self.assertRaises(AssertionError):
            check(d)


if __name__ == "__main__":
    unittest.main()
