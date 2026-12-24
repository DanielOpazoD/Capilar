"""Regresión del diseño pareado y auditoría del banco, independiente del lector."""

import json
import unittest
from collections import Counter

import numpy as np

import banco496 as b
import colisiones496 as c


class Banco496(unittest.TestCase):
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
                a, z = b.RANGES[tag][d["cell"]]
                self.assertTrue(a <= round(30 * d["goal"]) <= z)
                self.assertEqual(
                    d["band"], sum(round(30 * d["goal"]) >= v for v in (225, 240, 256))
                )
            for factor in ("motion", "neighbor"):
                self.assertEqual(sum(int(d[factor]) for d in design), 3 * n // 4)
            self.assertEqual(
                sum(bool(np.random.default_rng(h).integers(2)) for h in hands),
                {"desarrollo": 8, "examen": 14, "replica": 17, "extra": 17}[tag],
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

    def test_population_shift(self):
        expected = {
            "desarrollo": [4, 4, 4, 4],
            "examen": [4, 12, 12, 4],
            "replica": [12, 4, 4, 12],
            "extra": [8, 8, 8, 8],
        }
        for tag, g in b.GROUPS.items():
            samples = [b.design(s) for s in g]
            counts = Counter(d["band"] for d in samples)
            self.assertEqual([counts[i] for i in range(4)], expected[tag])
            for cell in range(8):
                self.assertEqual(
                    Counter(d["limit"] for d in samples if d["cell"] == cell),
                    {0.89: len(g) // 16, 0.895: len(g) // 16},
                )
        ref = sorted(
            round(b.design(s)["goal"] * 30)
            for s in b.GROUPS["extra"]
            if 7.5 <= b.design(s)["goal"] <= 8.5
        )
        self.assertEqual(ref, list(range(232, 248)))
        replica = [b.design(s)["goal"] for s in b.GROUPS["replica"]]
        self.assertEqual(sum(2 <= t < 6 for t in replica), 8)
        self.assertEqual(sum(6 <= t < 7.5 for t in replica), 4)
        self.assertEqual(sum(8.5 < t <= 9.5 for t in replica), 12)

    def test_constant8(self):
        d = json.loads((c.HERE / "Auditoria496.json").read_text())
        for tag, n in [
            ("desarrollo", 7),
            ("examen", 23),
            ("replica", 7),
            ("extra", 16),
            ("reserved", 30),
        ]:
            cohort = d[tag]
            stats = cohort["constant8"]
            self.assertEqual(stats["withinHalfStrict"], n)
            self.assertEqual(stats["withinHalfInclusive"], cohort["near"]["hands"])
            self.assertEqual(
                stats["beforeSix"] + stats["sixToLowerBand"], cohort["early"]["hands"]
            )
            self.assertEqual(
                cohort["early"]["hands"]
                + cohort["late"]["hands"]
                + cohort["near"]["hands"],
                cohort["all"]["hands"],
            )
            self.assertLess(stats["nearMAE"], 0.5)
            self.assertGreater(stats["mae"], stats["nearMAE"])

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
        np.random.default_rng(496).shuffle(rows)
        pairs = b.paired(rows)
        self.assertEqual(len(pairs), 6)
        for i, j in pairs:
            self.assertEqual(rows[i]["case"], "llega")
            self.assertEqual(rows[i] | {"case": "detenida"}, rows[j])
        with self.assertRaises(AssertionError):
            b.paired(rows + rows[:1])

    def test_timing_distribution(self):
        report = json.loads((c.HERE / "Auditoria496.json").read_text())
        for k, n in [
            ("desarrollo", 16),
            ("examen", 32),
            ("replica", 32),
            ("extra", 32),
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
        pairs = json.loads((c.HERE / "Colisiones496.json").read_text())["pairs"]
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

        from auditar496 import distribution

        report = json.loads((c.HERE / "Auditoria496.json").read_text())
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
        self.assertEqual(tuple(b.GROUPS), ("desarrollo", "examen", "replica", "extra"))
        hands = list(b.GROUPS["examen"]) + list(b.GROUPS["replica"])
        self.assertEqual(
            Counter(b.design(s)["band"] for s in hands), {0: 16, 1: 16, 2: 16, 3: 16}
        )
        self.assertEqual(sum(b.design(s)["neighbor"] for s in hands), 48)
        self.assertEqual(sum(b.design(s)["limit"] >= 0.885 for s in hands), 64)

    def test_hard_controls(self):
        # La matriz difícil contiene 32 controles al 89 y 32 al 89,5 %.
        for tag in ("examen", "replica", "extra"):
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

        data = json.loads((c.HERE / "Colisiones496.json").read_text())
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
        data = json.loads((c.HERE / "Colisiones496.json").read_text())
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
        data = json.loads((c.HERE / "Colisiones496.json").read_text())
        for pair in data["pairs"]:
            if pair["firstFrame"] is not None:
                continue
            rows = b.validate(pair["seed"])
            x, y = [r for r in rows if r["case"] != "nula" and r["crf"] == pair["crf"]]
            self.assertNotEqual(x["feed"], y["feed"])
            self.assertEqual(c.compare((pair["tag"], x, y)), pair)

    def test_container_and_images(self):
        # Un MP4 distinto puede producir exactamente la misma secuencia.
        collisions = json.loads((c.HERE / "Colisiones496.json").read_text())
        signals = json.loads((c.HERE / "HuellaBanco496.json").read_text())
        for cases, fields in (
            (collisions, signals),
            (collisions["extra"], signals["extra"]),
        ):
            trajectories = {
                r["seed"]: r for r in fields["pairs"] + fields["short"]["pairs"]
            }
            for pair in cases["pairs"]:
                if pair["sameFile"]:
                    self.assertIsNone(pair["firstFrame"])
                if pair["firstFrame"] is None:
                    self.assertIsNone(pair["sustainedFrame"])
                    self.assertIn(pair["crf"], (18, 28))
                    rows = trajectories[pair["seed"]]["trace"][str(pair["crf"])]
                    self.assertTrue(all(row[1:] == [0, 0, 0, 0] for row in rows))
        sample = [
            {"T": 8, "firstFrame": None, "sameFile": False},
            {"T": 8, "firstFrame": None, "sameFile": True},
        ]
        self.assertEqual(c.summarize(sample)["throughEnd"], 2)
        self.assertEqual(c.summarize(sample)["sameFile"], 1)

    def test_ranges(self):
        data = json.loads((c.HERE / "Colisiones496.json").read_text())
        for cell in range(8):
            actual = [r for r in data["pairs"] if r["cell"] == cell]
            self.assertEqual(len(actual), 24)
            self.assertEqual(len({r["seed"] for r in actual}), 8)
            for r in actual:
                lo, hi = b.RANGES[r["tag"]][cell]
                self.assertTrue(lo <= round(r["T"] * 30) <= hi)
        for name, lo, hi in [
            ("antes8", 0, 8),
            ("prolongados", 8, 10),
            ("entre7.5y8", 7.5, 8),
            ("banda", 7.5, 256 / 30),
            ("entre8y8.5", 8, 256 / 30),
            ("desde8.53", 256 / 30, 10),
            ("total", 0, 10),
        ]:
            for crf in b.CRFS:
                rows = [
                    r for r in data["pairs"] if lo <= r["T"] < hi and r["crf"] == crf
                ]
                self.assertEqual(c.summarize(rows), data["ranges"][f"{name}/{crf}"])

    def test_boundary(self):
        data = json.loads((c.HERE / "Auditoria496.json").read_text())
        self.assertEqual(len(data["references"]), 112)
        ref = [r for r in data["references"] if r["tag"] in c.TAGS]
        self.assertEqual(len(ref), 64)
        self.assertEqual(
            Counter(round(r["T"] * 30) for r in ref if r["T"] in {7.5, 8, 8.5}),
            {225: 1, 255: 1},
        )
        for k in ("lower", "upper"):
            self.assertEqual(data["reserved"][k]["hands"], 16)
        self.assertEqual(data["reserved"]["near"]["hands"], 32)
        self.assertEqual(data["reserved"]["near"]["timing"]["90.0"]["nLate"], 16)
        self.assertEqual(Counter(r["tag"] for r in ref), {"examen": 32, "replica": 32})

    def test_sustained(self):
        d = json.loads((c.HERE / "Colisiones496.json").read_text())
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
        from huellaBanco496 import orientation

        ref = np.array([[0, -1, 2, 0, 1, -3]])
        coded = np.array([[1, -2, 1, 0, -1, 0]])
        r = orientation(ref, coded)
        self.assertEqual(
            (r["reference"], r["same"], r["opposite"], r["outside"], r["net"]),
            (4, 2, 1, 1, 0.25),
        )
        moved = sum(
            (np.sign(ref) * np.sign(np.roll(coded, dx, axis=1))).sum() for dx in (-2, 2)
        )
        self.assertEqual(r["shiftedSum"], moved)
        self.assertEqual(r["local"], r["net"] - moved / 8)
        self.assertIsNone(orientation(ref * 0, coded)["net"])
        self.assertIsNone(orientation(ref * 0, coded)["local"])
        self.assertEqual(orientation(ref, ref)["net"], 1)
        self.assertEqual(orientation(ref, -ref)["net"], -1)
        constant = np.ones((24, 35), dtype=np.int16)
        self.assertEqual(orientation(constant, constant)["local"], 0)
        self.assertEqual(orientation(constant, constant)["net"], 1)

    def test_sequence(self):
        from huellaBanco496 import persistence, persistent

        local = [9, 8, 0, 0, 2]
        tied = [9, 5, 0, 8, 10]
        absent = [0, 0, 0, 5, 0]
        inverted = [9, 2, 7, 12, -18]
        self.assertEqual(
            persistent([local, tied, absent, inverted]), [True, False, False, False]
        )
        self.assertEqual(persistence([local] * 5, 0), (True, True))
        self.assertEqual(persistence([local] * 4 + [absent], 0), (False, False))
        self.assertEqual(persistence([local] * 5 + [tied] * 15, 15), (False, True))

    def test_signed_report(self):
        from huellaBanco496 import summarize

        raw = json.loads((c.HERE / "HuellaBanco496.json").read_text())
        pairs = json.loads((c.HERE / "Colisiones496.json").read_text())
        for data, source, n in ((raw, pairs, 32), (raw["extra"], pairs["extra"], 16)):
            self.assertEqual(data["proof"], source["proof"])
            self.assertEqual(data["offsetFrames"], [0, 15, 30, 45])
            self.assertEqual(data["traceFrames"], list(range(-4, 46)))
            self.assertEqual(data["window"], 5)
            self.assertEqual(len(data["pairs"]), n)
            band = {p["seed"]: p["T"] for p in source["pairs"] if 7.5 <= p["T"] <= 8.5}
            self.assertEqual(band, {p["seed"]: p["T"] for p in data["pairs"]})
            identical = {
                (p["seed"], str(p["crf"])) for p in source["pairs"] if p["sameFile"]
            }
            for r in data["pairs"]:
                self.assertEqual(set(r["crf"]), {"18", "28"})
                for crf, points in r["crf"].items():
                    self.assertEqual(len(points), 4)
                    trace = r["trace"][crf]
                    self.assertEqual(len(trace), 50)
                    for j, (ref, agree, opposite, outside, shifted) in enumerate(trace):
                        self.assertEqual(r["trace"]["18"][j][0], ref)
                        self.assertLessEqual(agree + opposite, ref)
                        self.assertLessEqual(abs(shifted), 2 * ref)
                        if (r["seed"], crf) in identical:
                            self.assertEqual(
                                (agree, opposite, outside, shifted), (0, 0, 0, 0)
                            )
                    for j, p in enumerate(points):
                        at = data["traceFrames"].index(data["offsetFrames"][j])
                        self.assertEqual(
                            [p[k] for k in data["traceColumns"]], trace[at]
                        )
                        ref = p["reference"]
                        self.assertEqual(
                            p["net"], (p["same"] - p["opposite"]) / ref if ref else None
                        )
                        self.assertEqual(
                            p["local"],
                            (2 * (p["same"] - p["opposite"]) - p["shiftedSum"])
                            / (2 * ref)
                            if ref
                            else None,
                        )
            for name, lo, hi in [
                ("band", 225, 255),
                ("lower", 225, 239),
                ("upper", 240, 255),
            ]:
                rows = [p for p in data["pairs"] if lo <= round(p["T"] * 30) <= hi]
                self.assertEqual(summarize(rows), data["summaries"][name])
                for group in data["summaries"][name].values():
                    ever = [entry["ever"] for entry in group]
                    self.assertEqual(ever, sorted(ever))
                    self.assertTrue(
                        all(
                            0 <= entry["now"] <= entry["ever"] <= len(rows)
                            for entry in group
                        )
                    )

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_signed_decoding(self):
        from huellaBanco496 import compare

        raw = json.loads((c.HERE / "HuellaBanco496.json").read_text())
        for row in (
            raw["pairs"][0],
            raw["extra"]["pairs"][-1],
            raw["short"]["pairs"][-1],
        ):
            self.assertEqual(compare(b.validate(row["seed"])), row)

    def test_short_trace(self):
        from huellaBanco496 import summarize

        src = json.loads((c.HERE / "HuellaBanco496.json").read_text())
        for group, tags in [(src, ("examen", "replica")), (src["extra"], ("extra",))]:
            short = group["short"]
            self.assertEqual(short["offsetFrames"], [0, 15])
            self.assertEqual(short["traceFrames"], list(range(-4, 16)))
            self.assertTrue(all(not 7.5 <= r["T"] <= 8.5 for r in short["pairs"]))
            all_rows = group["pairs"] + short["pairs"]
            self.assertEqual(len(all_rows), len(tags) * 32)
            self.assertEqual(
                {p["seed"] for p in all_rows}, {s for t in tags for s in b.GROUPS[t]}
            )
            for p in short["pairs"]:
                self.assertEqual(b.design(p["seed"])["goal"], p["T"])
                self.assertLessEqual(round(p["T"] * 30) + 15, 300)
                for level in ("18", "28"):
                    self.assertEqual(len(p["trace"][level]), 20)
                    self.assertEqual(len(p["crf"][level]), 2)
                    for k, offset in enumerate((0, 15)):
                        metric = p["crf"][level][k]
                        self.assertEqual(
                            p["trace"][level][offset + 4],
                            [metric[f] for f in group["traceColumns"]],
                        )
            for name, cond in (
                ("early", lambda r: r["T"] < 7.5),
                ("late", lambda r: r["T"] > 8.5),
            ):
                self.assertEqual(
                    summarize([r for r in all_rows if cond(r)], (0, 15)), short[name]
                )
            for tag in tags:
                self.assertEqual(
                    summarize(
                        [r for r in all_rows if r["seed"] in b.GROUPS[tag]], (0, 15)
                    ),
                    short["byTag"][tag],
                )

    def test_extra(self):
        proof = json.loads((c.HERE / "Auditoria496.json").read_text())
        extra = [p for p in proof["references"] if p["tag"] == "extra"]
        self.assertEqual({p["seed"] for p in extra}, set(range(31048001, 31048033)))
        self.assertEqual(
            Counter(p["T"] for p in extra if p["T"] in (7.5, 8, 8.5)),
            {8.0: 1},
        )
        self.assertEqual(proof["extra"]["near"]["hands"], 16)
        self.assertEqual(proof["extra"]["upper"]["hands"], 8)
        data = json.loads((c.HERE / "Colisiones496.json").read_text())["extra"]
        self.assertEqual(len(data["pairs"]), 96)
        for crf in b.CRFS:
            rows = [r for r in data["pairs"] if r["crf"] == crf]
            self.assertEqual({r["seed"] for r in rows}, set(b.GROUPS["extra"]))
            self.assertEqual(c.summarize(rows), data["results"][f"extra/{crf}"])
            self.assertEqual(
                c.summarize([r for r in rows if 7.5 <= r["T"] <= 8.5]),
                data["ranges"][f"banda/{crf}"],
            )
        duplicates = sorted(
            key
            for r in data["pairs"]
            if r["sameFile"]
            for key in (r["key"], r["control"])
        )
        self.assertEqual(duplicates, proof["extra"]["files"]["identical"])
        self.assertEqual(
            288 - len(duplicates) // 2, proof["extra"]["files"]["uniqueSHA"]
        )

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_extra_identity(self):
        from hashlib import sha256

        data = json.loads((c.HERE / "Colisiones496.json").read_text())["extra"]
        meta = [(b.ROOT / f"meta/{s}.json").read_bytes() for s in b.GROUPS["extra"]]
        self.assertEqual(data["proof"], sha256(b"".join(meta)).hexdigest())
        table = {r["key"]: r for entry in meta for r in json.loads(entry)}
        self.assertEqual(len(table), 288)
        for p in data["pairs"]:
            x, y = table[p["key"]], table[p["control"]]
            self.assertEqual((x["case"], y["case"]), ("llega", "detenida"))
            self.assertEqual(p["seed"], x["seed"])
            self.assertEqual(p["seed"], y["seed"])
            self.assertEqual(p["T"], x["T"])
            self.assertEqual(p["sameFile"], x["sha"] == y["sha"])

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
        self.assertEqual(len(ids), 1008)
        self.assertEqual(len(sources), 336)
        self.assertEqual(Counter(pairs.values()), {3: 336})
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
        all((b.ROOT / f"prueba/inputs_{k}.npz").exists() for k in b.GROUPS),
        "Requiere los perfiles",
    )
    def test_profiles(self):
        for tag, group in b.GROUPS.items():
            n = 9 * len(group)
            self.assertTrue((b.ROOT / f"prueba/salida_{tag}.json").exists())
            self.assertEqual(len(b.profiles(tag)["valid"]), n)
            self.assertEqual(set(b.inputs(tag)), {"std", "plus", "minus"})
            for matrices in b.inputs(tag).values():
                self.assertTrue(all(len(m) == n for m in matrices))


if __name__ == "__main__":
    unittest.main()
