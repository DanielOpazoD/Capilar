"""Banco 520. Regresión de las referencias y de la evidencia de imagen sin abrir predicciones."""

import json
import unittest
from collections import Counter

import huellaBanco502 as h
import numpy as np

import auditar520 as c
import banco520 as b
import huella520 as post

EXPECTED = {
    "desarrollo": (2, 2, 3, 1),
    "examen": (5, 3, 6, 2),
    "replica": (4, 4, 6, 2),
    "extra": (5, 3, 6, 2),
}
RAW = (b.ROOT / "meta").is_dir()


class Banco520(unittest.TestCase):
    def test_design(self):
        self.assertEqual(tuple(EXPECTED), tuple(b.GROUPS))
        keys = set()
        for i, (tag, ids) in enumerate(b.GROUPS.items()):
            n = sum(EXPECTED[tag])
            self.assertEqual(ids, range(31064001 + i * 1000, 31064001 + i * 1000 + n))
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
                lo, hi = b.RANGES[tag][x["cell"]]
                self.assertTrue(lo <= f <= hi)
            for key in range(8):
                strata = [x for x in d if x["cell"] == key]
                self.assertEqual(len({x["goal"] for x in strata}), len(strata))
                if len(strata) == 2:
                    self.assertEqual({x["limit"] for x in strata}, {0.89, 0.895})
            self.assertEqual(
                Counter(x["cell"] for x in d), {k: n // 8 for k in range(8)}
            )
            self.assertEqual(
                Counter(x["limit"] for x in d), {0.89: n // 2, 0.895: n // 2}
            )
        self.assertEqual(len(keys), 56)

    def test_central_band(self):
        cases = [b.design(s) for tag in c.TAGS for s in b.GROUPS[tag]]
        frames = [round(x["goal"] * 30) for x in cases]
        self.assertEqual(Counter(x["band"] for x in cases), {0: 14, 1: 10, 2: 18, 3: 6})
        self.assertEqual((frames.count(240), frames.count(255)), (1, 0))
        self.assertEqual(len(cases), 48)
        self.assertEqual(
            Counter(x["limit"] for x in cases if x["band"] == 2), {0.89: 9, 0.895: 9}
        )

    def test_factors(self):
        for seeds in b.GROUPS.values():
            d = [b.design(s) for s in seeds]
            n = len(seeds)
            signs = []
            for key in ("light", "family", "contrast", "arm", "motion", "neighbor"):
                vals = sorted({x[key] for x in d})
                self.assertEqual(len(vals), 2)
                s = np.array([1 if x[key] == vals[0] else -1 for x in d])
                self.assertEqual(s.sum(), 0)
                signs.append(s)
            signs.append(signs[3] * signs[4])
            x = np.stack(signs)
            np.testing.assert_array_equal(x @ x.T, np.eye(len(signs)) * n)
            self.assertEqual(
                Counter((z["arm"], z["motion"]) for z in d),
                {(a, m): n // 4 for a in (0, 2) for m in (0, 1)},
            )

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
            {"seed": s, "crf": c, "case": q}
            for c in b.CRFS
            for q in b.CASES
            for s in (1, 2)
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
        self.assertEqual(json.loads(json.dumps(c.design())), self.summary())

    def summary(self):
        return json.loads((c.HERE / "Auditoria520.json").read_text())

    def overview(self):
        return json.loads((c.HERE / "Colisiones520.json").read_text())

    def test_cohorts(self):
        result = self.summary()
        self.assertEqual(len(result["references"]), 56)
        stats = result["reserved"]
        self.assertEqual(
            stats["bands520"], {"antes7": 6, "7a8": 18, "8a8.5": 18, "despues8.5": 6}
        )
        self.assertEqual(
            stats["armMotion"], {f"{a}/{m}": 12 for a in (0, 2) for m in (0, 1)}
        )
        self.assertEqual(stats["files"]["rows"], 432)
        for k, n in [("all", 48), ("lower", 10), ("upper", 18), ("near", 28)]:
            self.assertEqual(stats[k]["hands"], n)
            self.assertEqual(stats[k]["timing"]["90.0"]["n"], n)
            self.assertEqual(stats[k]["timing"]["90.0"]["nControl"], 0)

    def test_zone_thresholds(self):
        y = np.zeros((2, 301, 2))
        y[0, 12:, 0] = 0.89
        y[0, 11:, 1] = 0.90
        y[1, 300:, 1] = 0.90
        np.testing.assert_array_equal(c.first_crossing(y), [[301, 11], [301, 300]])
        weights = np.array([0.9, 0.1])
        self.assertEqual(c.first_crossing(y @ weights).tolist(), [301, 301])
        self.assertEqual(c.first_crossing(y @ weights, level=0.5).tolist(), [12, 301])

    def test_zones(self):
        report = self.summary()
        with np.load(c.HERE / "Zonas520.npz", allow_pickle=False) as archive:
            self.assertEqual(
                set(archive.files), {"seed", "weights", "llega", "detenida"}
            )
            data = dict(archive)
        result = c.compare(data, report["references"])
        self.assertEqual(result, report["zones"])
        self.assertEqual(result["n"], 48)
        self.assertEqual(result["zones"], 48 * 13)
        self.assertLessEqual(result["stoppedWeightedMajority"], result["stoppedAny"])
        self.assertLessEqual(
            result["medianCrossingHits"], result["medianCrossingKnown"]
        )
        self.assertLessEqual(result["medianCrossingKnown"], result["n"])
        # Una permutación de las referencias debe ser detectada.
        with self.assertRaises(AssertionError):
            c.compare(data, report["references"][::-1])
        swapped = dict(data)
        swapped["llega"] = data["detenida"]
        with self.assertRaises(AssertionError):
            c.compare(swapped, report["references"])
        if RAW:
            for key, orig in c.zones().items():
                np.testing.assert_array_equal(data[key], orig)

    def test_optical_censoring(self):
        z = {
            "n": 3,
            "time": None,
            "confirmed": False,
            "times": [6.0, 9.75, 10.3] + [None] * 22,
            "weights": [0.55, 0.2, 0.25] + [0.0] * 22,
        }
        row = post.optical(z)
        self.assertEqual(row["median25"], 9.75)
        self.assertEqual(row["weighted25"], 6.0)
        self.assertEqual(row["extrapolated95"], 2)
        self.assertEqual(row["extrapolated10"], 1)
        self.assertIsNone(row["clock"])
        with self.assertRaises(AssertionError):
            post.optical(dict(z, n=4))
        with self.assertRaises(AssertionError):
            post.optical(dict(z, confirmed=True))

    def test_cross_mesh(self):
        with np.load(c.HERE / "Zonas520.npz", allow_pickle=False) as archive:
            refs = post.references(dict(archive), self.summary()["references"])
        # Predicciones artificiales para probar el signo, el pareo y los denominadores.
        empty = {
            "n": 0,
            "time": None,
            "confirmed": False,
            "times": [None] * 25,
            "weights": [0.0] * 25,
        }
        rows = []
        for (seed, case), ref in refs.items():
            t = ref["truth"]
            for crf in b.CRFS:
                z = empty
                if t is not None and crf < 28:
                    z = {
                        "n": 25,
                        "time": t - 0.25,
                        "confirmed": crf == 0,
                        "times": [t - 0.75] * 25,
                        "weights": [1 / 25] * 25,
                    }
                rows.append(
                    {
                        "seed": seed,
                        "tag": ref["tag"],
                        "key": f"{seed}/{case}/{crf}",
                        "T": t,
                        "case": case,
                        "crf": crf,
                        "zones": z,
                    }
                )
        report = post.analyze(rows, refs)
        self.assertIsInstance(json.dumps(report, allow_nan=False), str)
        positive = report["llega"]["all"]
        self.assertEqual(positive["files"], 144)
        self.assertEqual(positive["hands"], 48)
        self.assertEqual(positive["noFit"], 48)
        self.assertEqual(positive["vsGlobal"]["confirmed"]["n"], 48)
        self.assertEqual(positive["vsGlobal"]["clock"]["n"], 96)
        self.assertAlmostEqual(positive["vsGlobal"]["clock"]["bias"], -0.25)
        self.assertAlmostEqual(positive["vsGlobal"]["median25"]["mae"], 0.75)
        self.assertAlmostEqual(positive["clockVsMedian25"]["bias"], 0.5)
        self.assertGreater(report["detenida"]["all"]["censoredMedian13"], 0)
        self.assertNotIn("vsGlobal", report["detenida"]["all"])
        self.assertNotIn("censoredMedian13", report["nula"]["all"])
        with self.assertRaises(AssertionError):
            post.analyze(rows[:-1] + rows[:1], refs)

    def test_clocks(self):
        data = self.overview()
        self.assertEqual(data["proof"], self.summary()["proof"])
        self.assertEqual(
            data["frames"], [210, 225, 240, 247, 255, 262, 270, 277, 285, 292, 297, 300]
        )
        self.assertEqual(len(data["pairs"]), 144)
        self.assertEqual(data["groups"], c.assemble(data["pairs"]))
        for group in data["groups"].values():
            for v in group.values():
                self.assertEqual(v["n"], sum(x["n"] for x in v["armMotion"].values()))
                counts = [v[str(t)]["identical"] for t in c.CLOCK]
                self.assertEqual(counts, sorted(counts, reverse=True))
                self.assertGreaterEqual(
                    v["T90"]["identical"], v["T90+0.5"]["identical"]
                )

    def test_prefixes(self):
        self.assertEqual(
            c.PREFIXES, tuple(int(t * 30) for t in (8.25, 8.75, 9.25, 9.75))
        )
        for group in self.overview()["groups"].values():
            for crf, v in group.items():
                counts = [v[str(t)]["reached"] for t in c.CLOCK]
                self.assertEqual(counts, sorted(counts))
                self.assertEqual(counts[-1], v["n"])
                for t in c.PREFIXES:
                    z = v[str(t)]
                    self.assertLessEqual(z["reachedIdentical"], z["identical"])
                    self.assertLessEqual(
                        z.get("reachedPersistent", 0) + z["reachedIdentical"],
                        z["reached"],
                    )
                if crf != "0":
                    self.assertEqual(sum(v["retention"].values()), v["247"]["reached"])

    def test_interventions(self):
        d = [b.design(seed) for tag in c.TAGS for seed in b.GROUPS[tag]]
        self.assertEqual(Counter(r["family"] for r in d), {"weibull": 24, "doble": 24})
        self.assertEqual(
            Counter(r["light"] for r in d),
            {"estable": 16, "rebote": 16, "inversa": 8, "descenso": 8},
        )

    def test_collisions(self):
        pairs = self.overview()["pairs"]
        self.assertEqual(len({p["key"] for p in pairs}), 144)
        self.assertEqual(len({p["control"] for p in pairs}), 144)
        for r in pairs:
            self.assertLessEqual(r["split"], r["T"])
            if r["sameFile"]:
                self.assertIsNone(r["first"])
        files = self.summary()["reserved"]["files"]
        equal = sorted(
            k for r in pairs if r["sameFile"] for k in (r["key"], r["control"])
        )
        self.assertEqual(equal, files["identical"])
        self.assertEqual(files["uniqueSHA"], 432 - len(equal) // 2)

    @unittest.skipUnless(RAW, "Faltan videos")
    def test_redecode(self):
        rows = self.overview()["pairs"]
        sample = {p["seed"] for p in rows if p["first"] is None or p["T"] in {240, 255}}
        for seed in sorted(sample):
            self.assertEqual(c.inspect(seed), [x for x in rows if x["seed"] == seed])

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
                        if not arr.exists():
                            self.assertIn("reject", attrs)
                        else:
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
