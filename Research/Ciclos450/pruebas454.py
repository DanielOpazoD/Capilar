from hashlib import sha256
import json
import unittest
import numpy as np
from datos452 import HERE
from lector454 import manifest, SEAL
from politica453 import reader, extract
from metricas454 import mark


class Test454(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(s)
            for s in (HERE / "Evaluacion454.jsonl").read_text().splitlines()
        ]

    def test_sello(self):
        self.assertEqual(manifest(), json.loads(SEAL.read_text()))

    def test_sources(self):
        cloud = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(cloud["verified"])
        restore = json.loads((HERE / "nube/Restauracion.json").read_text())
        for k in ("roleDelta", "serviceDelta", "pilotBuckets"):
            self.assertEqual(restore[k], 0)
        for key, path in [("program", "nube/entrenar452.py"), ("model", "train452.py")]:
            self.assertEqual(
                sha256((HERE / path).read_bytes()).hexdigest(), cloud["sources"][key]
            )
        for i in range(16):
            file = HERE / f"nube/pesos/color{i}.npz"
            card = json.loads(file.with_suffix(".json").read_text())
            self.assertEqual(card["sha256"], sha256(file.read_bytes()).hexdigest())
            self.assertEqual(
                (card["arm"], card["fold"], card["index"]), (i // 4, i % 4, i)
            )
            for k, v in cloud["sources"].items():
                self.assertEqual(v, card[k])

    def test_single_clip(self):
        for r in self.rows:
            x = extract(r)
            self.assertFalse(
                set(x)
                & {
                    "crf",
                    "T",
                    "tag",
                    "neighbor",
                    "case",
                    "start",
                    "seed",
                    "key",
                    "sha",
                    "limit",
                    "pair",
                    "band",
                }
            )
            self.assertEqual(reader(x), (r["454"], r["reason"]))
            self.assertIsNone(reader(dict(r, valid=False))[0])
            abstain = dict(r, **{"448": None, "opt": 0.99})
            self.assertIsNone(reader(abstain)[0])
            if r["454"] and r["448"] and r["454"]["side"] == -1:
                self.assertLessEqual(abs(r["454"]["t"] - r["448"]["t"]), 0.2500001)
            if r["454"] and not r["448"]:
                self.assertLess(r["opt"], 0.5)
                self.assertAlmostEqual(r["454"]["at"], r["origin"] + 9.9)
                self.assertIsNone(reader(dict(r, quality=0))[0])
                self.assertIsNone(reader(dict(r, gap8=0))[0])
                self.assertIsNone(reader(dict(r, new=dict(r["new"], gain=0)))[0])

    def test_duplicate(self):
        cases = {}
        for r in self.rows:
            val = r["454"]
            other = cases.setdefault(r["sha"], val)
            self.assertEqual(bool(other), bool(val))
            if val:
                self.assertEqual(other["side"], val["side"])
                self.assertAlmostEqual(other["t"] or 0, val["t"] or 0, places=4)
        self.assertEqual(len(cases), 429)

    def test_counts(self):
        self.assertEqual(len({r["seed"] for r in self.rows}), 48)
        self.assertEqual(len({r["pair"] for r in self.rows}), 144)
        for c in [0, 18, 28]:
            s = [r for r in self.rows if r["crf"] == c]
            self.assertEqual(len(s), 144)
            self.assertEqual(sum(6 <= (r["T"] or 0) < 8 for r in s), 30)
            self.assertEqual(sum(not r["T"] for r in s), 96)

    def test_strict(self):
        r = dict(start=4, T=7)
        self.assertEqual(mark(r, dict(at=12, t=7.5, side=-1))["hit"], 0)
        self.assertEqual(mark(r, dict(at=10, t=7, side=-1))["fp"], 1)
        self.assertEqual(mark(dict(r, T=None, case="detenida"), dict(at=13, t=None, side=1))["fp"], 1)
        self.assertEqual(mark(dict(r, T=8), dict(at=13, t=7.95, side=-1))["wrong"], 1)

    def test_no_invalid_tensor(self):
        from inferir452 import predict

        for x in [
            np.full((1, 38, 124), np.nan),
            np.ones((2, 37, 124)),
            np.ones((0, 38, 124)),
        ]:
            with self.assertRaises(ValueError):
                predict(x)


if __name__ == "__main__":
    unittest.main()
