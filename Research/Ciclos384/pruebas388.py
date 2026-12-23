"""Recalcular cifras desde los CSV, sin GPU, perfiles ni PyTorch."""

import csv
import json
import unittest
from collections import defaultdict

import numpy as np

from metricas388 import READERS, REFS, load, main, mark
from pares388 import main as matched
from probabilidad388 import main as probability
from verificar387 import HERE, digest, verify


def saved(k):
    return json.loads((HERE / (k + ".json")).read_text())


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rr = load("Evaluacion388.csv")
        cls.results = saved("Resultados388")

    def test_seal(self):
        for name, expected in saved("Sello388").items():
            if not name.startswith("../"):
                self.assertEqual(digest(HERE / name), expected)

    def test_gpu(self):
        self.assertEqual(verify(), 38400)
        restored = saved("nube/Nube")["restoration"]
        self.assertEqual(
            restored["serviceDelta"] + restored["roleDelta"] + restored["pilotBuckets"],
            0,
        )
        for i in range(16):
            with np.load(
                HERE / "nube/pesos" / f"color{i}.npz", allow_pickle=False
            ) as f:
                self.assertTrue(all(np.isfinite(f[k]).all() for k in f))

    def test_metrics(self):
        self.assertEqual(self.results, main())
        self.assertEqual(saved("Probabilidad388"), probability())

    def test_paired(self):
        d = saved("Pares388")
        self.assertEqual(d, matched())
        self.assertEqual(
            d["n"] * 4, self.results["tables"]["principal"]["slow"]["final"]["n"]
        )
        self.assertTrue(all(0 < v["n"] <= d["complete"] for v in d["at9s"].values()))

    def test_posterior(self):
        from informacion388 import main as info

        self.assertEqual(saved("Informacion388"), info())
        for r in self.rr:
            mass = float(r["conjunto_utility"])
            self.assertTrue(0 <= mass <= float(r["conjunto_event"]) + 1e-8)
            self.assertTrue(0 <= float(r["conjunto_double"]) <= 1)
            self.assertTrue(0.5 <= float(r["conjunto_best"]) <= 8)

    def test_forensics(self):
        from fallos388 import main as diagnostic

        s = saved("Fallos388")
        self.assertEqual(s, diagnostic())
        for key, g in s["slow"].items():
            v = self.results["tables"][key]["slow"]["final"]
            self.assertEqual(g["final"]["points"], v["valid"])
            self.assertEqual(g["final"]["hits"], v["joint"])
        for key in ["red382", "normal", "doble", "pares", "ambos", "conjunto"]:
            self.assertIn("higher", saved("Pares388")["stress"]["all"][key])

    def test_identity(self):
        outputs = defaultdict(set)
        for r in self.rr:
            outputs[r["sha"]].add((r["final_side"], r["final_t"]))
        self.assertEqual(len(outputs), self.results["unique"])
        self.assertTrue(all(len(s) == 1 for s in outputs.values()))

    def test_new_hands(self):
        for tag, lo, n in [
            ("examen", 30401001, 20),
            ("replica", 30402001, 20),
            ("estres", 30404001, 100),
        ]:
            hands = [int(r["seed"]) for r in self.rr if r["tag"] == tag]
            self.assertEqual(set(hands), set(range(lo, lo + n)))
            self.assertTrue(
                all(hands.count(k) == (2 if n == 100 else 16) for k in set(hands))
            )

    def test_labels(self):
        r = {"T": 8, "start": 2, "x_side": "1", "x_at": 10, "x_t": ""}
        self.assertEqual(mark(r, "x")["long"], 1)
        self.assertEqual(mark(dict(r, T=""), "x")["controlFP"], 1)
        self.assertEqual(mark(dict(r, x_at=9.999), "x")["early"], 1)
        self.assertEqual(mark(dict(r, x_t=8.5), "x")["joint"], 0)
        self.assertEqual(mark(dict(r, x_t=8.49), "x")["joint"], 1)
        self.assertEqual(mark(dict(r, T=7.99), "x")["over"], 1)

    def test_replay(self):
        logs = saved("Paridad388")
        keys = {r["key"] for r in logs}
        self.assertEqual(len(keys), len(logs))
        self.assertTrue(all(v["delta"] < 1e-4 for v in logs))
        for r in self.rr:
            if r["final_side"] != r["anterior_side"]:
                self.assertIn(r["key"], keys)

    def test_curves(self):
        curves = saved("Curvas388")
        self.assertEqual(set(curves), {r["key"] for r in self.rr})
        for r in self.rr:
            c = curves[r["key"]]
            for v in c.values():
                self.assertEqual(len(v), 38)
                self.assertTrue(np.isfinite(v).all())
            self.assertAlmostEqual(sum(c["density"]), 1.0)
            self.assertAlmostEqual(sum(c["density"][30:]), float(r["conjunto_p8"]))
            self.assertGreaterEqual(float(r["conjunto_event"]), 0)
            self.assertLessEqual(
                float(r["conjunto_event"]) + float(r["conjunto_stop"]), 1.000001
            )

    def test_new_cases(self):
        for r in self.rr:
            if r["final_side"] and not r["anterior_side"]:
                self.assertEqual(r["valid"], "1")
                self.assertAlmostEqual(float(r["final_at"]), float(r["origin"]) + 9.9)
            if r["final_side"] and r["anterior_side"]:
                self.assertEqual(r["final_side"], r["anterior_side"])
                self.assertEqual(r["final_at"], r["anterior_at"])

    def test_alerts(self):
        with (HERE / "Alertas388.csv").open() as f:
            rows = list(csv.DictReader(f))
        for k in READERS:
            for field in ("controlFP", "early", "under", "over"):
                self.assertEqual(
                    {r["key"] for r in rows if r[k] == field},
                    {r["key"] for r in self.rr if r["stats"][k].get(field)},
                )

    def test_gate(self):
        gate = self.results["gate"]
        self.assertEqual(
            gate["passed"], all(v for k, v in gate.items() if k != "passed")
        )
        for tag in ("examen", "replica", "estres"):
            safe = all(
                not r["stats"]["final"].get(k)
                or all(r["stats"][m].get(k) for m in REFS)
                for r in self.rr
                if r["tag"] == tag
                for k in ("under", "over", "fp")
            )
            self.assertEqual(safe, gate[tag])


if __name__ == "__main__":
    unittest.main()
