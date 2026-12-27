"""Pruebas deterministas, en perfiles inventados y sin bancos reales."""

import json
import random
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from medir import audit, gate, score, validate


def emission(t, error=0.2):
    return dict(onset=2.0, at=11.9, t90=t + error) if t is not None else None


def example(n=2, slow=6.5):
    rows = []
    for i in range(n):
        t = (2.5, None, slow, None, None, None, 2.5, slow, None, None)
        for j, u in enumerate(t):
            rows.append(
                dict(
                    seed=i,
                    key=f"fake-{i}-{j}",
                    T=u,
                    slot=j,
                    start=2.0,
                    arm=("prueba", "testigo")[i % 2],
                    camera=f"cam{i % 3}",
                    glove=bool(i % 3),
                    mode="ficticio",
                    base=emission(u),
                    anchor=emission(u),
                    origin=emission(u),
                    event=emission(u, 0.0),
                )
            )
    return rows


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.best = audit(example(), False)

    def test_complete(self):
        r = self.best
        self.assertTrue(r["pass"] and r["replication"]["pass"])
        self.assertEqual(r["global"]["all"]["event"]["hit"], 8)
        self.assertEqual(r["global"]["slow"]["event"]["hit"], 4)
        self.assertEqual(r["global"]["paired"]["total"]["event"]["stableHit"], 4)
        self.assertEqual(
            r["global"]["paired"]["total"]["ci"]["bothHitRate"], [0.0, 0.0]
        )
        self.assertEqual(r["glove"]["false"]["event"]["hit"], 4)
        self.assertEqual(r["global"]["slow"]["ci"]["coverage"], [0.0, 0.0])
        self.assertAlmostEqual(r["global"]["slow"]["ci"]["mae"][0], -0.2)
        self.assertEqual(r["global"]["bands"]["0"]["event"]["hit"], 4)
        self.assertIsNone(r["global"]["bands"]["8"]["event"]["mae"])

    def test_fail_closed(self):
        for name, pname in [("all", "total"), ("slow", "slow")]:
            for k in ("hit", "valid", "precision", "mae", "bothHit"):
                b = deepcopy(self.best["global"])
                if k == "bothHit":
                    b["paired"][pname]["event"][k] -= 1
                else:
                    b[name]["event"][k] = b[name]["base"][k] + (1 if k == "mae" else -1)
                self.assertIn(f"{name}.{k}", gate(b)["failed"])

    def test_missing(self):
        r = audit(example(slow=5.0), False)
        self.assertFalse(r["pass"])
        self.assertIn("slow.pairs", r["gate"]["missingDenominators"])
        self.assertIsNone(r["global"]["slow"]["ci"]["precision"])
        rows = example()
        for row in rows:
            if row["slot"] in (2, 7):
                row["event"] = None
        r = audit(rows, False)
        self.assertIn("slow.event.valid", r["gate"]["missingDenominators"])
        self.assertFalse(r["pass"])

    def test_comparator_fp(self):
        rows = example()
        rows[1]["event"] = rows[1]["base"] = emission(3.0)
        rows[3]["anchor"] = emission(3.0)
        r = audit(rows, False)
        self.assertEqual(r["gate"]["failed"], ["noNewVs82B", "noNewVs85"])
        self.assertFalse(r["pass"])
        self.assertEqual(r["newFPsAnchor"], ["fake-0-1"])
        self.assertEqual(r["newFPs"], [])
        self.assertEqual(r["recoveredFPsAnchor"], ["fake-0-3"])
        rows[2]["event"]["at"] = 8.35
        r = audit(rows, False)
        self.assertEqual(r["newFPs"], ["fake-0-2"])
        self.assertEqual(r["global"]["all"]["event"]["early"], 1)
        self.assertEqual(r["global"]["all"]["event"]["false_control"], 1)

    def test_thresholds(self):
        rows = example()
        self.assertFalse(score(rows[0], emission(2.5, 0.5))["hit"])
        rows[6]["event"] = emission(2.5, 0.2)
        r = audit(rows, False)
        p = r["global"]["paired"]["total"]["event"]
        self.assertEqual((p["bothHit"], p["stableHit"]), (4, 3))

    def test_replication(self):
        rows = example()
        for row in rows[10:]:
            row["event"] = row["base"]
        r = audit(rows, False)
        self.assertTrue(r["pass"])
        self.assertTrue(r["replication"]["noRegressionBoth"])
        self.assertEqual(r["replication"]["testigo"]["failed"], ["strictGlobal"])
        self.assertFalse(r["replication"]["pass"])

    def test_stratified(self):
        rows = example(4)
        for row in rows[::10]:
            if row["arm"] == "testigo":
                row["base"] = None
        r = audit(rows, False)
        self.assertEqual(r["global"]["all"]["ci"]["gainRate"], [0.125, 0.125])
        self.assertEqual(
            r["global"]["paired"]["total"]["ci"]["bothHitRate"], [0.25, 0.25]
        )
        random.Random(321).shuffle(rows)
        self.assertEqual(r, audit(rows, False))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            audit(example())
        with self.assertRaises(ValueError):
            validate(example()[1:])
        rows = example()
        rows[6]["T"] += 0.25
        with self.assertRaises(ValueError):
            validate(rows)
        rows = example()
        rows[1]["key"] = rows[0]["key"]
        with self.assertRaises(ValueError):
            validate(rows)
        rows = example()
        rows[2]["event"]["at"] = float("nan")
        with self.assertRaises(ValueError):
            validate(rows)

    def test_frozen(self):
        rows = example()
        for row in rows:
            row["anchor"] = row["event"]
        r = audit(rows, False)
        self.assertEqual(r["global"]["slow"]["ciVs85"]["mae"], [0.0, 0.0])
        self.assertEqual(r["vs85"]["failed"], ["strictGlobal"])
        self.assertAlmostEqual(
            r["global"]["risk"]["anyNewFP"]["anchor"]["upper95IfZero"], 1 - 0.05**0.5
        )
        self.assertTrue(r["pass"])

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "entrada.json", Path(tmp) / "salida.json"
            for n in (48, 96):
                rows = example(n)
                for i in range(0, n, 3):
                    rows[10 * i]["base"] = None
                src.write_text(json.dumps(rows))
                result = subprocess.check_output(
                    [
                        sys.executable,
                        "-B",
                        str(Path(__file__).with_name("medir.py")),
                        str(src),
                        str(dst),
                    ]
                )
                r = json.loads(dst.read_text())
                self.assertTrue(json.loads(result)["pass"])
                self.assertEqual(r["global"]["hands"], n)
                self.assertEqual(r["global"]["all"]["event"]["valid"], 4 * n)
                self.assertEqual(r["global"]["paired"]["total"]["gains"], n // 3)
                self.assertEqual(len(r["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
