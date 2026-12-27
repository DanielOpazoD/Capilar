"""Regresión del diseño pareado y auditoría del banco, independiente del lector."""

import json
import unittest
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np

import banco454 as b
from pixeles454 import summarize

DATA = Path(__file__).with_name("Pixeles454.json")


class Banco454(unittest.TestCase):
    def test_factorial(self):
        factors = ("family", "light", "motion", "contrast", "arm", "neighbor")
        used = set()
        for tag, hands in b.GROUPS.items():
            n = len(hands)
            self.assertEqual(n, 16 if tag == "desarrollo" else 24)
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
            np.testing.assert_array_equal(x @ x.T, np.eye(6) * n)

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
        np.random.default_rng(454).shuffle(rows)
        pairs = b.paired(rows)
        self.assertEqual(len(pairs), 6)
        for i, j in pairs:
            self.assertEqual(rows[i]["case"], "llega")
            self.assertEqual(rows[i] | {"case": "detenida"}, rows[j])
        with self.assertRaises(AssertionError):
            b.paired(rows + rows[:1])

    def test_pixel_boundaries(self):
        def pair(frame, n):
            return {
                "firstFrame": frame,
                "sameFile": False,
                "T": 7,
                "support": [10] * n + [9] * (15 - n),
            }

        values = summarize(
            [pair(f, n) for f, n in zip((None, 210, 211, 225, 226), (7, 7, 8, 8, 8))]
        )
        self.assertEqual(
            values,
            {
                "n": 5,
                "sameFile": 0,
                "sameMovie": 1,
                "throughT90": 4,
                "throughHalf": 2,
                "persistent": 3,
            },
        )

    def test_pixel_audit(self):
        data = json.loads(DATA.read_text())
        self.assertEqual((data["clips"], data["rgbVideos"]), (576, 192))
        self.assertEqual(len(data["pairs"]), 192)
        self.assertEqual(len({(r["seed"], r["crf"]) for r in data["pairs"]}), 192)
        for tag, group in b.GROUPS.items():
            for c in b.CRFS:
                rows = [r for r in data["pairs"] if r["tag"] == tag and r["crf"] == c]
                self.assertEqual(data["results"][f"{tag}/{c}"], summarize(rows))
                self.assertEqual({r["seed"] for r in rows}, set(group))
                for r in rows:
                    d = b.design(r["seed"])
                    self.assertTrue(all(r[k] == d[k] for k in ("neighbor", "limit")))
                    self.assertEqual(r["T"], d["goal"])
                    self.assertEqual(len(r["support"]), 15)

    @unittest.skipUnless((b.ROOT / "meta").is_dir(), "Requiere los videos regenerados")
    def test_videos(self):
        data = json.loads(DATA.read_text())
        hands = [s for group in b.GROUPS.values() for s in group]
        digest = sha256(
            b"".join((b.ROOT / "meta" / f"{s}.json").read_bytes() for s in hands)
        )
        self.assertEqual(digest.hexdigest(), data["proof"])
        b.verify_identity()
