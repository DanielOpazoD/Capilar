"""Banco 502. Regresión de las referencias y de la evidencia de imagen sin abrir predicciones."""

from collections import Counter
from hashlib import sha256
import json
import unittest

import numpy as np

import banco502 as b
import colisiones502 as c
import huellaBanco502 as h
from auditar502 import distribution


EXPECTED = {
    "desarrollo": (2, 2, 3, 1),
    "examen": (3, 6, 12, 3),
    "replica": (6, 6, 6, 6),
    "extra": (3, 4, 6, 3),
}
RAW = (b.ROOT / "meta").is_dir()


class Banco502(unittest.TestCase):
    def test_design(self):
        self.assertEqual(tuple(EXPECTED), tuple(b.GROUPS))
        keys = set()
        for i, (tag, ids) in enumerate(b.GROUPS.items()):
            n = sum(EXPECTED[tag])
            self.assertEqual(ids, range(31049001 + i * 1000, 31049001 + i * 1000 + n))
            self.assertFalse(keys.intersection(ids))
            keys.update(ids)
            d = [b.design(s) for s in ids]
            self.assertEqual(
                [sum(x["band"] == g for x in d) for g in range(4)], list(EXPECTED[tag])
            )
            for x in d:
                f = round(x["goal"] * 30)
                self.assertAlmostEqual(x["goal"], f / 30)
                self.assertEqual(
                    x["band"], sum(f >= cutoff for cutoff in (225, 240, 256))
                )
                if tag == "extra" and x["cell"] == 7:
                    self.assertTrue(180 <= f <= 224 or 256 <= f <= 270)
                else:
                    lo, hi = b.RANGES[tag][x["cell"]]
                    self.assertTrue(lo <= f <= hi)
            self.assertEqual(
                Counter(x["cell"] for x in d), {k: n // 8 for k in range(8)}
            )
            self.assertEqual(
                Counter(x["limit"] for x in d), {0.89: n // 2, 0.895: n // 2}
            )
        self.assertEqual(len(keys), 72)

    def test_central_band(self):
        cases = [b.design(s) for tag in c.TAGS for s in b.GROUPS[tag]]
        frames = [round(x["goal"] * 30) for x in cases]
        self.assertEqual(
            Counter(x["band"] for x in cases), {0: 12, 1: 16, 2: 24, 3: 12}
        )
        self.assertEqual((frames.count(240), frames.count(255)), (2, 2))
        self.assertEqual(len(cases), 64)
        self.assertEqual(
            Counter(x["limit"] for x in cases if x["band"] == 2), {0.89: 12, 0.895: 12}
        )

    def test_factors(self):
        for seeds in b.GROUPS.values():
            d = [b.design(s) for s in seeds]
            n = len(seeds)
            signs = []
            for key in ("light", "family", "contrast", "arm"):
                vals = sorted({x[key] for x in d})
                self.assertEqual(len(vals), 2)
                s = np.array([1 if x[key] == vals[0] else -1 for x in d])
                self.assertEqual(s.sum(), 0)
                signs.append(s)
            x = np.stack(signs)
            np.testing.assert_array_equal(x @ x.T, np.eye(len(signs)) * n)
            for key in ("motion", "neighbor"):
                self.assertEqual(sum(x[key] for x in d), 3 * n // 4)

    def test_labels(self):
        for limit in (0.89, 0.895):
            labels = b.labels(np.minimum(np.arange(301) / 300, limit))
            self.assertIsNone(labels["90.0"])
            self.assertEqual(labels["88.5"], 266 / 30)
        self.assertEqual(b.labels(np.arange(301) / 300)["90.0"], 9)
        self.assertTrue(all(x is None for x in b.labels(None).values()))
        with self.assertRaises(AssertionError):
            b.labels(np.ones(301))

    def test_pairing(self):
        rows = [
            dict(seed=s, crf=c, case=q) for c in b.CRFS for q in b.CASES for s in (1, 2)
        ]
        pairs = b.paired(rows)
        self.assertEqual(len(pairs), 6)
        for i, j in pairs:
            self.assertEqual(rows[j], dict(rows[i], case="detenida"))
        with self.assertRaises(AssertionError):
            b.paired(rows + rows[:1])

    def test_persistence(self):
        yes = [100, 61, 20, 0, 0]
        no = [100, 30, 40, 0, 0]
        self.assertEqual(h.persistence([yes] * 5, 0), (True, True))
        self.assertEqual(h.persistence([yes] * 4 + [no], 0), (False, False))
        self.assertEqual(h.persistence([yes] * 5 + [no] * 15, 15), (False, True))
        self.assertEqual(h.persistent([[100, 61, 20, 0, 82]]), [False])

    def test_local(self):
        x = np.zeros((4, 6), dtype=np.int16)
        x[1:3, 2] = [2, -3]
        self.assertEqual(h.orientation(x, x)["net"], 1)
        self.assertEqual(h.orientation(x, -x)["local"], -1)
        self.assertEqual(h.orientation(x, np.ones_like(x))["local"], 0)
        self.assertIsNone(h.orientation(np.zeros_like(x), x)["local"])

    @unittest.skipUnless(RAW, "Faltan videos")
    def test_identity(self):
        b.verify_identity()
        summary = json.loads((c.HERE / "Auditoria502.json").read_text())
        proof = sha256()
        for tag, ids in b.GROUPS.items():
            rr = []
            for seed in ids:
                raw = (b.ROOT / f"meta/{seed}.json").read_bytes()
                rr.extend(json.loads(raw))
                proof.update(raw)
            self.assertEqual(json.loads(json.dumps(distribution(rr))), summary[tag])
        self.assertEqual(summary["proof"], proof.hexdigest())

    @unittest.skipUnless(RAW, "Faltan videos")
    def test_shared_prefix(self):
        for ids in b.GROUPS.values():
            for seed in ids:
                rows = json.loads((b.ROOT / f"meta/{seed}.json").read_text())
                active, stopped, empty = rows[::3]
                self.assertIsNone(empty["recovery"])
                np.testing.assert_array_equal(
                    np.minimum(active["recovery"], stopped["limit"]),
                    stopped["recovery"],
                )
                for key in (
                    "seed",
                    "start",
                    "target",
                    "other",
                    "fingers",
                    "neighbor",
                    "neighbor_T",
                    "glove",
                    "motion",
                    "light",
                    "frames",
                    "contrast",
                ):
                    self.assertEqual({row[key] for row in rows}, {active[key]})
                self.assertEqual(active["frames"], round(active["start"] * 30) + 301)

    def test_cohorts(self):
        summary = json.loads((c.HERE / "Auditoria502.json").read_text())
        reserved = summary["reserved"]
        self.assertEqual(len(summary["references"]), 72)
        for name, n in [
            ("all", 64),
            ("upper", 24),
            ("lower", 16),
            ("early", 12),
            ("late", 12),
            ("near", 40),
        ]:
            x = reserved[name]
            self.assertEqual(x["hands"], n)
            self.assertEqual(x["timing"]["90.0"]["n"], n)
            self.assertEqual(x["timing"]["90.0"]["avgDelta"], 0)
            self.assertEqual(x["timing"]["90.0"]["nControl"], 0)
            self.assertEqual(x["timing"]["88.5"]["nControl"], n)
        self.assertEqual(reserved["files"]["rows"], 576)
        self.assertEqual(reserved["upper"]["min"], 8)
        self.assertEqual(reserved["upper"]["max"], 8.5)
        ticks = Counter(
            round(r["T"] * 30)
            for r in summary["references"]
            if r["tag"] != "desarrollo" and 8 <= r["T"] <= 8.5
        )
        self.assertEqual(set(ticks), set(range(240, 256)) - {247})
        self.assertEqual(ticks[240], 2)
        self.assertEqual(ticks[255], 2)

    def test_collisions(self):
        summary = json.loads((c.HERE / "Colisiones502.json").read_text())
        cohort = json.loads((c.HERE / "Auditoria502.json").read_text())["reserved"]
        rr = summary["pairs"]
        self.assertEqual(len(rr), 192)
        self.assertEqual(len({r["key"] for r in rr}), 192)
        self.assertEqual(len({r["control"] for r in rr}), 192)
        self.assertEqual(Counter(r["crf"] for r in rr), {crf: 64 for crf in b.CRFS})
        for r in rr:
            if r["sameFile"]:
                self.assertIsNone(r["firstFrame"])
        equal = sorted(k for r in rr if r["sameFile"] for k in (r["key"], r["control"]))
        self.assertEqual(cohort["files"]["identical"], equal)
        self.assertEqual(cohort["files"]["uniqueSHA"], 576 - len(equal) // 2)
        for c0 in b.CRFS:
            active = [r for r in rr if r["crf"] == c0 and 8 <= r["T"] <= 8.5]
            self.assertEqual(c.summarize(active), summary["ranges"][f"entre8y8.5/{c0}"])

    def test_clock(self):
        summary = json.loads((c.HERE / "Colisiones502.json").read_text())
        clock = summary["clock"]
        self.assertEqual(
            clock,
            c.fixed_report(clock["samples"], summary["pairs"])
            | {"frames": list(c.CLOCK)},
        )
        self.assertEqual(clock["frames"], [240, 255, 270, 285, 300])
        upper = clock["groups"]["upper"]
        self.assertEqual([x["crossed"] for x in upper], [2, 24, 24, 24, 24])
        for label, items in clock["groups"].items():
            for crf in ("0", "18", "28"):
                counts = [x["crfs"][crf]["indistinguishable"] for x in items]
                self.assertEqual(counts, sorted(counts, reverse=True))
                if crf != "0":
                    for x in items:
                        v = x["crfs"][crf]
                        self.assertLessEqual(
                            v["persistent"] + v["indistinguishable"], x["n"]
                        )

    @unittest.skipUnless(RAW, "Faltan videos")
    def test_movie_pairs(self):
        summary = json.loads((c.HERE / "Colisiones502.json").read_text())
        proof = sha256()
        for tag in c.TAGS:
            for seed in b.GROUPS[tag]:
                proof.update((b.ROOT / f"meta/{seed}.json").read_bytes())
        self.assertEqual(proof.hexdigest(), summary["proof"])
        for p in summary["pairs"]:
            if p["firstFrame"] is not None:
                continue
            rows = b.validate(p["seed"])
            x, y = [r for r in rows if r["crf"] == p["crf"] and r["case"] != "nula"]
            self.assertEqual(c.compare((p["tag"], x, y)), p)

    @unittest.skipUnless(RAW, "Faltan videos")
    def test_both_routes(self):
        raw = json.loads((c.HERE / "HuellaBanco502.json").read_text())
        rr = raw["pairs"] + raw["short"]["pairs"]
        for r in (
            min(rr, key=lambda r: r["T"]),
            max(rr, key=lambda r: r["T"]),
            next(r for r in rr if r["T"] == 8.5),
        ):
            self.assertEqual(h.compare(b.validate(r["seed"])), r)
        self.assertEqual(
            h.summarize([r for r in rr if 8 <= r["T"] <= 8.5]),
            raw["summaries"]["upper"],
        )

    @unittest.skipUnless(
        all((b.ROOT / f"prueba/inputs_{tag}.npz").exists() for tag in b.GROUPS),
        "Faltan perfiles",
    )
    def test_profiles(self):
        for tag, ids in b.GROUPS.items():
            n = 9 * len(ids)
            self.assertEqual(len(b.profiles(tag)["valid"]), n)
            if RAW:
                for seed in ids:
                    rows = json.loads((b.ROOT / f"meta/{seed}.json").read_text())
                    for item in rows:
                        shot = b.ROOT / "fotos" / (item["key"] + ".json")
                        attrs = json.loads(shot.read_text())
                        self.assertEqual(attrs["sha"], item["sha"])
                        arr = shot.with_suffix(".npz")
                        if arr.exists():
                            with np.load(arr, allow_pickle=False) as archive:
                                self.assertEqual(archive["sha"].item(), item["sha"])
                                self.assertAlmostEqual(
                                    archive["start"].item(), attrs["start"]
                                )
            self.assertEqual(set(b.inputs(tag)), {"std", "minus", "plus"})
            for inputs in b.inputs(tag).values():
                self.assertTrue(all(len(v) == n for v in inputs))


if __name__ == "__main__":
    unittest.main()
