"""Regresión del diseño pareado y auditoría del banco, independiente del lector."""

import json
import unittest
from collections import Counter

import numpy as np

import banco484 as b
import colisiones484 as c


class Banco484(unittest.TestCase):
    def test_factorial(self):
        factors = ("family", "light", "contrast", "arm")
        used = set()
        for tag, hands in b.GROUPS.items():
            n = len(hands)
            self.assertEqual(n, 16 if tag == "desarrollo" else 32)
            self.assertFalse(set(hands) & used)
            used.update(hands)
            design = [b.design(h) for h in hands]
            self.assertEqual(
                Counter(d["cell"] for d in design), Counter(list(range(8)) * (n // 8))
            )
            self.assertEqual(
                Counter(d["limit"] for d in design), Counter(b.LIMITS * (n // 8))
            )
            for d in design:
                a, z = b.FRAMES[d["cell"]]
                self.assertTrue(a <= round(30 * d["goal"]) <= z)
                self.assertEqual(
                    d["band"], sum(round(30 * d["goal"]) >= v for v in (225, 240, 256))
                )
            for factor in ("motion", "neighbor"):
                self.assertEqual(sum(int(d[factor]) for d in design), 3 * n // 4)
            self.assertEqual(
                sum(bool(np.random.default_rng(h).integers(2)) for h in hands),
                {"desarrollo": 8, "examen": 16, "replica": 16}[tag],
            )
            columns = []
            for name in factors:
                vals = {d[name] for d in design}
                self.assertEqual(len(vals), 2)
                column = np.array([1 if d[name] == min(vals) else -1 for d in design])
                self.assertEqual(column.sum(), 0)
                for cell in range(8):
                    self.assertLessEqual(
                        abs(
                            sum(x for d, x in zip(design, column) if d["cell"] == cell)
                        ),
                        1,
                    )
                columns.append(column)
            x = np.stack(columns)
            np.testing.assert_array_equal(x @ x.T, np.eye(4) * n)

    def test_first_crossing(self):
        ramp = np.arange(301) / 300
        self.assertEqual(b.labels(ramp)["90.0"], 9)
        self.assertEqual(b.labels(np.minimum(ramp, 0.885))["88.5"], 266 / 30)
        self.assertIsNone(b.labels(np.minimum(ramp, 0.895))["90.0"])
        self.assertTrue(all(v is None for v in b.labels(None).values()))

    def test_pairing(self):
        rows = [
            {"seed": s, "crf": c, "case": k}
            for k in b.CASES
            for s in (1, 2)
            for c in b.CRFS
        ]
        np.random.default_rng(484).shuffle(rows)
        pairs = b.paired(rows)
        self.assertEqual(len(pairs), 6)
        for i, j in pairs:
            self.assertEqual(rows[i]["case"], "llega")
            self.assertEqual(rows[i] | {"case": "detenida"}, rows[j])
        with self.assertRaises(AssertionError):
            b.paired(rows + rows[:1])

    def test_timing_distribution(self):
        report = json.loads((c.HERE / "Auditoria484.json").read_text())
        for k, n in [
            ("desarrollo", 16),
            ("examen", 32),
            ("replica", 32),
            ("reserved", 64),
        ]:
            g = report[k]
            self.assertEqual(g["files"]["rows"], 9 * n)
            self.assertEqual(g["long"]["hands"], n // 2)
            self.assertEqual(g["before"]["hands"], n // 2)
            self.assertGreaterEqual(g["long"]["min"], 8)
            self.assertLessEqual(g["long"]["max"], 9.5)
            self.assertLess(g["before"]["max"], 8)
            self.assertEqual(
                g["all"]["timing"]["90.0"],
                {"n": n, "avgDelta": 0.0, "nLate": n // 2, "nControl": 0},
            )
            self.assertEqual(g["all"]["timing"]["88.5"]["nControl"], n)
        pairs = json.loads((c.HERE / "Colisiones484.json").read_text())["pairs"]
        duplicates = sorted(
            key for r in pairs if r["sameFile"] for key in (r["key"], r["control"])
        )
        self.assertEqual(duplicates, report["reserved"]["files"]["identical"])
        self.assertEqual(
            report["reserved"]["files"]["uniqueSHA"], 576 - len(duplicates) // 2
        )

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_distribution_audit(self):
        from hashlib import sha256

        from auditar484 import distribution

        report = json.loads((c.HERE / "Auditoria484.json").read_text())
        proof = sha256()
        for k, hands in b.GROUPS.items():
            rows = []
            for seed in hands:
                raw = (b.ROOT / f"meta/{seed}.json").read_bytes()
                proof.update(raw)
                rows.extend(json.loads(raw))
            self.assertEqual(json.loads(json.dumps(distribution(rows))), report[k])
        self.assertEqual(proof.hexdigest(), report["proof"])

    def test_time_counts(self):
        self.assertEqual(len(b.GROUPS), 3)
        hands = list(b.GROUPS["examen"]) + list(b.GROUPS["replica"])
        self.assertEqual(
            Counter(b.design(s)["band"] for s in hands), {0: 8, 1: 24, 2: 24, 3: 8}
        )
        self.assertEqual(sum(b.design(s)["neighbor"] for s in hands), 48)
        self.assertEqual(sum(b.design(s)["limit"] >= 0.885 for s in hands), 64)

    def test_hard_controls(self):
        # La matriz difícil contiene 32 controles al 89 y 32 al 89,5 %.
        for tag in ("examen", "replica"):
            levels = Counter(b.design(s)["limit"] for s in b.GROUPS[tag])
            self.assertEqual(levels, {0.89: 16, 0.895: 16})
            for s in b.GROUPS[tag]:
                d = b.design(s)
                self.assertTrue(0 < d["limit"] < 0.90)
                self.assertEqual(
                    b.labels(np.minimum(np.arange(301) / 300, d["limit"]))["90.0"], None
                )

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_audited_identity(self):
        # Sin las etiquetas del lector. Se valida la unión entre el informe y la fuente.
        from hashlib import sha256

        data = json.loads((c.HERE / "Colisiones484.json").read_text())
        meta = [
            (b.ROOT / f"meta/{seed}.json").read_bytes()
            for tag in c.TAGS
            for seed in b.GROUPS[tag]
        ]
        self.assertEqual(data["proof"], sha256(b"".join(meta)).hexdigest())
        table = {r["key"]: r for h in meta for r in json.loads(h)}
        self.assertEqual(len(table), 576)
        for pair in data["pairs"]:
            x, z = table[pair["key"]], table[pair["control"]]
            self.assertEqual((x["case"], z["case"]), ("llega", "detenida"))
            for k in ("seed", "crf", "neighbor"):
                self.assertEqual(x[k], z[k])
                self.assertEqual(x[k], pair[k])
            self.assertEqual(pair["T"], x["T"])
            self.assertEqual(pair["limit"], z["limit"])
            self.assertEqual(pair["sameFile"], x["sha"] == z["sha"])
            self.assertNotEqual(x["feed"], z["feed"])
            self.assertEqual((x["target"], x["other"]), (z["target"], z["other"]))

    def test_cutoff(self):
        rows = [
            {"T": 6, "sameFile": False, "firstFrame": f}
            for f in (-1, 0, 180, 181, 195, None)
        ]
        self.assertEqual(
            c.summarize(rows),
            {
                "n": 6,
                "sameFile": 0,
                "beforeRelease": 1,
                "throughT90": 3,
                "throughHalf": 1,
                "throughEnd": 1,
            },
        )

    def test_collisions(self):
        data = json.loads((c.HERE / "Colisiones484.json").read_text())
        self.assertEqual((data["fps"], data["marginFrames"]), (30, 15))
        self.assertEqual(len(data["pairs"]), 192)
        for tag in c.TAGS:
            for level in b.CRFS:
                rows = [
                    r for r in data["pairs"] if r["tag"] == tag and r["crf"] == level
                ]
                self.assertEqual({r["seed"] for r in rows}, set(b.GROUPS[tag]))
                self.assertEqual(c.summarize(rows), data["results"][f"{tag}/{level}"])
                for r in rows:
                    self.assertEqual(b.design(r["seed"])["goal"], r["T"])
                    if r["sameFile"]:
                        self.assertIsNone(r["firstFrame"])
                    if r["firstFrame"] is not None:
                        self.assertLessEqual(r["firstFrame"], 300)
                        self.assertGreaterEqual(r["firstFrame"], r["tissueFirst"])
                    self.assertLessEqual(r["tissueFirst"], round(r["T"] * 30))

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_late_frames(self):
        """Se comparó hasta el final. Un MP4 idéntico no puede diferir en los píxeles."""
        data = json.loads((c.HERE / "Colisiones484.json").read_text())
        for pair in data["pairs"]:
            if pair["firstFrame"] is not None:
                continue
            rows = b.validate(pair["seed"])
            x, y = [r for r in rows if r["case"] != "nula" and r["crf"] == pair["crf"]]
            self.assertNotEqual(x["feed"], y["feed"])
            self.assertEqual(c.compare((pair["tag"], x, y)), pair)

    def test_ranges(self):
        data = json.loads((c.HERE / "Colisiones484.json").read_text())
        for cell in range(8):
            actual = [r for r in data["pairs"] if r["cell"] == cell]
            self.assertEqual(len(actual), 24)
            self.assertEqual(len({r["seed"] for r in actual}), 8)
            lo, hi = b.FRAMES[cell]
            self.assertTrue(all(lo <= round(r["T"] * 30) <= hi for r in actual))
        for name, lo, hi in [
            ("antes8", 0, 8),
            ("prolongados", 8, 10),
            ("entre7.5y8", 7.5, 8),
            ("banda", 7.5, 8.51),
            ("entre8y8.5", 8, 8.51),
            ("desde8.53", 8.51, 10),
            ("total", 0, 10),
        ]:
            for crf in b.CRFS:
                rows = [
                    r for r in data["pairs"] if lo <= r["T"] < hi and r["crf"] == crf
                ]
                self.assertEqual(c.summarize(rows), data["ranges"][f"{name}/{crf}"])

    def test_boundary(self):
        data = json.loads((c.HERE / "Auditoria484.json").read_text())
        self.assertEqual(len(data["references"]), 80)
        ref = [r for r in data["references"] if r["tag"] != "desarrollo"]
        self.assertEqual(len(ref), 64)
        self.assertEqual(
            Counter(round(r["T"] * 30) for r in ref if r["T"] in {7.5, 8, 8.5}),
            {225: 1, 240: 1, 255: 2},
        )
        for k in ("lower", "upper"):
            self.assertEqual(data["reserved"][k]["hands"], 24)
        self.assertEqual(data["reserved"]["near"]["hands"], 48)
        self.assertEqual(data["reserved"]["near"]["timing"]["90.0"]["nLate"], 24)
        self.assertEqual(Counter(r["tag"] for r in ref), {"examen": 32, "replica": 32})

    def test_sustained(self):
        d = json.loads((c.HERE / "Colisiones484.json").read_text())
        for p in d["pairs"]:
            if p["sustainedFrame"] is not None:
                self.assertGreaterEqual(p["sustainedFrame"], p["firstFrame"] + 2)
        for v in d["support"].values():
            self.assertEqual(v["firstFrame"], sorted(v["firstFrame"]))
            self.assertEqual(v["sustainedFrame"], sorted(v["sustainedFrame"]))
            self.assertTrue(
                all(
                    a >= b
                    for a, b in zip(v["firstFrame"], v["sustainedFrame"], strict=True)
                )
            )

    def test_signed_overlap(self):
        from huellaBanco484 import orientation

        ref = np.array([0, -1, 2, 0, 1, -3])
        coded = np.array([1, -2, 1, 0, -1, 0])
        self.assertEqual(
            orientation(ref, coded),
            {"reference": 4, "same": 2, "opposite": 1, "outside": 1, "net": 0.25},
        )
        self.assertIsNone(orientation(ref * 0, coded)["net"])
        self.assertEqual(orientation(ref, ref)["net"], 1)
        self.assertEqual(orientation(ref, -ref)["net"], -1)

    def test_signed_report(self):
        from huellaBanco484 import summarize

        raw = json.loads((c.HERE / "HuellaBanco484.json").read_text())
        pairs = json.loads((c.HERE / "Colisiones484.json").read_text())
        self.assertEqual(raw["proof"], pairs["proof"])
        self.assertEqual(raw["offsetFrames"], [0, 15, 30])
        self.assertEqual(len(raw["pairs"]), 48)
        band = {p["seed"]: p["T"] for p in pairs["pairs"] if 7.5 <= p["T"] <= 8.5}
        self.assertEqual(band, {p["seed"]: p["T"] for p in raw["pairs"]})
        identical = {
            (p["seed"], str(p["crf"])) for p in pairs["pairs"] if p["sameFile"]
        }
        for r in raw["pairs"]:
            self.assertEqual(set(r["crf"]), {"18", "28"})
            for c0, points in r["crf"].items():
                self.assertEqual(len(points), 3)
                for j, p in enumerate(points):
                    n = p["reference"]
                    self.assertEqual(r["crf"]["18"][j]["reference"], n)
                    self.assertLessEqual(p["same"] + p["opposite"], n)
                    self.assertEqual(
                        p["net"], (p["same"] - p["opposite"]) / n if n else None
                    )
                    if (r["seed"], c0) in identical:
                        self.assertEqual(
                            (p["same"], p["opposite"], p["outside"]), (0, 0, 0)
                        )
        for name, lo, hi in [
            ("band", 225, 255),
            ("lower", 225, 239),
            ("upper", 240, 255),
        ]:
            pairs = [p for p in raw["pairs"] if lo <= round(p["T"] * 30) <= hi]
            self.assertEqual(summarize(pairs), raw["summaries"][name])

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_signed_decoding(self):
        from huellaBanco484 import compare

        raw = json.loads((c.HERE / "HuellaBanco484.json").read_text())
        for row in (raw["pairs"][0], raw["pairs"][-1]):
            self.assertEqual(compare(b.validate(row["seed"])), row)

    @unittest.skipUnless(
        all(
            (b.ROOT / f"meta/{seed}.json").exists()
            for seed in range(31039001, 31039033)
        ),
        "Requiere la ampliación",
    )
    def test_extra(self):
        # No importar extension484, que modifica los grupos en el proceso.
        from unittest.mock import patch

        extra = range(31039001, 31039033)
        with patch.dict(b.GROUPS, {"extra": extra}):
            b.verify_identity()
            labels = [b.design(seed) for seed in extra]
            self.assertEqual(
                Counter(d["band"] for d in labels), {0: 4, 1: 12, 2: 12, 3: 4}
            )
            hashes = {}
            inputs = set()
            for seed in extra:
                rows = json.loads((b.ROOT / f"meta/{seed}.json").read_text())
                for r in rows:
                    self.assertEqual(
                        hashes.setdefault(r["sha"], (seed, r["crf"])), (seed, r["crf"])
                    )
                    inputs.add(r["feed"])
            self.assertEqual(len(inputs), 3 * len(extra))
            for f in list(
                (b.ROOT.parents[1] / "ciclos450/banco/meta").glob("*.json")
            ) + [
                b.ROOT / f"meta/{h}.json"
                for group in ("desarrollo", "examen", "replica")
                for h in b.GROUPS[group]
            ]:
                for old in json.loads(f.read_text()):
                    self.assertNotIn(old["sha"], hashes)
                    self.assertNotIn(old["feed"], inputs)

    def test_incomplete(self):
        incomplete = b.labels(np.minimum(np.arange(301) / 300, 0.89))
        self.assertEqual(incomplete["89.0"], 267 / 30)
        self.assertIsNone(incomplete["89.5"])
        self.assertIsNone(incomplete["90.0"])
        self.assertIsNone(incomplete["95.0"])
        with self.assertRaises(AssertionError):
            b.labels(np.r_[np.zeros(299), 0.25, 0.24])

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_videos(self):
        b.verify_identity()
        seen = {}
        ids = set()
        pairs = Counter()
        sources = set()
        for seeds in b.GROUPS.values():
            for seed in seeds:
                rows = json.loads((b.ROOT / f"meta/{seed}.json").read_text())
                real, stopped, empty = rows[::3]
                self.assertTrue(
                    all(
                        r["glove"] == bool(np.random.default_rng(seed).integers(2))
                        for r in rows
                    )
                )
                np.testing.assert_allclose(
                    stopped["recovery"],
                    np.minimum(real["recovery"], stopped["limit"]),
                    rtol=0,
                    atol=1e-9,
                )
                self.assertIsNone(empty["recovery"])
                self.assertEqual(len({r["start"] for r in rows}), 1)
                sources.update(r["feed"] for r in rows)
                for r in rows:
                    # Si dos archivos son idénticos, pertenecen a la misma mano y formato.
                    self.assertEqual(
                        seen.setdefault(r["sha"], (seed, r["crf"])), (seed, r["crf"])
                    )
                    self.assertNotIn(r["key"], ids)
                    ids.add(r["key"])
                    pairs[r["pair"]] += 1
                    self.assertEqual(r["frames"], 301 + round(r["start"] * 30))
                    self.assertNotEqual(r["target"], r["other"])
        self.assertEqual(len(ids), 720)
        self.assertEqual(len(sources), 240)
        self.assertEqual(Counter(pairs.values()), {3: 240})
        source = b.ROOT.parents[2] / "Research/Ciclos450/Evaluacion454.jsonl"
        for line in source.read_text().splitlines():
            old = json.loads(line)
            self.assertNotIn(old["sha"], seen)
            self.assertNotIn(old["key"], ids)
            self.assertNotIn(old["pair"], pairs)
        oldmeta = b.ROOT.parents[1] / "ciclos450/banco/meta"
        for f in oldmeta.glob("*.json"):
            for old in json.loads(f.read_text()):
                self.assertNotIn(old["sha"], seen)
                self.assertNotIn(old["key"], ids)
                self.assertNotIn(old["pair"], pairs)
                self.assertNotIn(old["feed"], sources)

    @unittest.skipUnless(
        (b.ROOT / "prueba/salida_replica.json").exists(), "Requiere los perfiles"
    )
    def test_profiles(self):
        for tag, group in b.GROUPS.items():
            n = 9 * len(group)
            self.assertEqual(len(b.read(tag)), n)
            self.assertEqual(len(b.profiles(tag)["valid"]), n)
            self.assertEqual(set(b.inputs(tag)), {"std", "plus", "minus"})
            for matrices in b.inputs(tag).values():
                self.assertTrue(all(len(m) == n for m in matrices))


if __name__ == "__main__":
    unittest.main()
