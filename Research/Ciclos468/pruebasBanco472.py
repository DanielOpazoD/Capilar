"""Regresión del diseño pareado y auditoría del banco, independiente del lector."""

import json
import unittest
from collections import Counter

import numpy as np

import banco472 as b
import colisiones472 as c


class Banco472(unittest.TestCase):
    def test_factorial(self):
        factors = ("family", "light", "contrast", "arm")
        used = set()
        for tag, hands in b.GROUPS.items():
            n = len(hands)
            self.assertEqual(n, 8 if tag == "desarrollo" else 24)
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
                self.assertEqual(d["band"], sum(d["goal"] >= v for v in (6, 7, 8)))
            for factor in ("motion", "neighbor"):
                self.assertEqual(sum(int(d[factor]) for d in design), 3 * n // 4)
            self.assertEqual(
                sum(bool(np.random.default_rng(h).integers(2)) for h in hands),
                6 if n == 8 else 16,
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
        np.random.default_rng(472).shuffle(rows)
        pairs = b.paired(rows)
        self.assertEqual(len(pairs), 6)
        for i, j in pairs:
            self.assertEqual(rows[i]["case"], "llega")
            self.assertEqual(rows[i] | {"case": "detenida"}, rows[j])
        with self.assertRaises(AssertionError):
            b.paired(rows + rows[:1])

    def test_time_counts(self):
        self.assertEqual(len(b.GROUPS), 3)
        hands = list(b.GROUPS["examen"]) + list(b.GROUPS["replica"])
        self.assertEqual(
            Counter(b.design(s)["band"] for s in hands), {0: 6, 1: 12, 2: 18, 3: 12}
        )
        self.assertEqual(sum(b.design(s)["neighbor"] for s in hands), 36)
        self.assertEqual(sum(b.design(s)["limit"] >= 0.885 for s in hands), 48)

    def test_hard_controls(self):
        # La matriz difícil contiene 24 controles al 89 y 24 al 89,5 %.
        for tag in ("examen", "replica"):
            levels = Counter(b.design(s)["limit"] for s in b.GROUPS[tag])
            self.assertEqual(levels, {0.89: 12, 0.895: 12})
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

        data = json.loads((c.HERE / "Colisiones472.json").read_text())
        meta = [
            (b.ROOT / f"meta/{seed}.json").read_bytes()
            for tag in c.TAGS
            for seed in b.GROUPS[tag]
        ]
        self.assertEqual(data["proof"], sha256(b"".join(meta)).hexdigest())
        table = {r["key"]: r for h in meta for r in json.loads(h)}
        self.assertEqual(len(table), 432)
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
            },
        )

    def test_collisions(self):
        data = json.loads((c.HERE / "Colisiones472.json").read_text())
        self.assertEqual((data["fps"], data["marginFrames"]), (30, 15))
        self.assertEqual(len(data["pairs"]), 144)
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
                        self.assertLessEqual(r["firstFrame"], round(r["T"] * 30) + 15)

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_late_frames(self):
        """Extiende hasta el último cuadro las comparaciones censuradas a +0,5 s."""
        from unittest.mock import patch

        data = json.loads((c.HERE / "Colisiones472.json").read_text())
        for pair in data["pairs"]:
            if pair["firstFrame"] is not None:
                continue
            rows = b.validate(pair["seed"])
            x, y = [r for r in rows if r["case"] != "nula" and r["crf"] == pair["crf"]]
            cross = round(x["T"] * 30)
            with patch.object(c, "MARGIN", 300 - cross):
                result = c.compare((pair["tag"], x, y))
            first = result["firstFrame"]
            if first is not None:
                self.assertGreater(first, cross + data["marginFrames"])
                self.assertLessEqual(first, 300)
                self.assertFalse(pair["sameFile"])
            print(
                pair["seed"],
                "cuadros tras T90 hasta la primera diferencia",
                first - cross if first is not None else "ninguna",
            )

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
        self.assertEqual(len(ids), 504)
        self.assertEqual(len(sources), 168)
        self.assertEqual(Counter(pairs.values()), {3: 168})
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
