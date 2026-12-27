"""Comprobaciones de integridad, casos límite, remuestreo, videos y paridad."""

import csv
import json
import unittest
from collections import defaultdict
from hashlib import sha256

import numpy as np

import metricas364 as a
from panel364 import compression


def load(name):
    return json.loads((a.HERE / (name + ".json")).read_text())


class Auditoria(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = {name: a.read(name) for name in a.BANKS}
        cls.result = a.main()

    def test_local_seal(self):
        for f, digest in load("Sello364").items():
            if not f.startswith("../"):
                self.assertEqual(sha256((a.HERE / f).read_bytes()).hexdigest(), digest)

    def test_inputs(self):
        models = load("Modelos361")
        self.assertEqual(
            {k: v["n"] for k, v in models.items()},
            {"codec": 960, "event": 720, "slow": 480, "offset": 480},
        )
        for v in models.values():
            self.assertTrue(np.isfinite(v["theta"]).all())
            self.assertEqual(len(v["theta"]), len(v["mean"]) + 1)
            self.assertTrue((np.array(v["sd"]) > 0).all())

    def test_boundary(self):
        r = {"T": "8", "start": "2", "p_at": "10", "p_t": "7.99", "p_side": "-1"}
        self.assertEqual(a.mark(r, "p")["under"], 1)
        self.assertEqual(a.mark(r, "p")["joint"], 0)
        self.assertEqual(a.mark(dict(r, p_t="8.5", p_side="1"), "p")["hit"], 0)
        self.assertEqual(a.mark(dict(r, p_at="9.999"), "p"), {"fp": 1, "early": 1})
        self.assertEqual(a.mark(dict(r, p_at="", p_t="", p_side=""), "p"), {})

    def test_category(self):
        r = {"T": "8", "start": "2", "p_at": "11.9", "p_t": "", "p_side": "1"}
        z = a.mark(r, "p")
        self.assertEqual(z["long"], 1)
        self.assertNotIn("valid", z)
        self.assertNotIn("joint", z)
        self.assertEqual(a.mark(dict(r, T=""), "p"), {"fp": 1, "controlFP": 1})
        self.assertEqual(a.mark(dict(r, T="7.99"), "p")["over"], 1)
        self.assertEqual(a.mark(dict(r, p_at="9.9"), "p")["early"], 1)

    def test_samples(self):
        audit = load("Auditoria362")
        self.assertEqual(audit["count"], 1644)
        self.assertEqual(sum(map(len, self.bank.values())), 3904)
        self.assertEqual(
            len({r["sha"] for k, v in self.bank.items() if k != "Previo" for r in v}),
            audit["distinct"],
        )
        hands = set()
        for tag, n in (
            ("Examen", 30),
            ("Replica", 30),
            ("Factor", 12),
            ("Estres", 150),
        ):
            rows = self.bank[tag]
            current = {r["seed"] for r in rows}
            self.assertEqual(len(current), n)
            self.assertTrue(hands.isdisjoint(current))
            hands.update(current)
            self.assertEqual(len(rows), audit[tag.lower()]["videos"])
            self.assertEqual(sum(bool(r["T"]) for r in rows), len(rows) // 2)
        self.assertEqual(sum(float(r["T"] or 0) >= 8 for r in self.bank["Estres"]), 100)
        self.assertEqual({r["light"] for r in self.bank["Estres"]}, {"descenso"})

    def test_actual_decisions(self):
        for rows in self.bank.values():
            for r in rows:
                s = r["principal_side"]
                if not s:
                    continue
                if r["base_side"]:
                    self.assertEqual(s, r["base_side"])
                    self.assertEqual(r["principal_at"], r["base_at"])
                    continue
                self.assertEqual(r["m_eligible"], "True")
                self.assertEqual(r["loss"], "False")
                self.assertTrue(r["codec"])
                self.assertAlmostEqual(
                    float(r["principal_at"]), float(r["m_start"]) + 9.9
                )
                if s == "1":
                    self.assertFalse(r["principal_t"])
                    self.assertGreaterEqual(float(r["m_before8"]), 0.1)
                    self.assertLessEqual(float(r["m_after8"]), 0.1)
                    self.assertEqual(r["reason"], "categoría")
                else:
                    self.assertEqual(s, "-1")
                    self.assertLess(float(r["principal_t"]), 7.4)
                    self.assertEqual(r["reason"], "nueva cifra")

    def test_aggregates(self):
        for g in self.result["groups"].values():
            for k in a.MODES:
                for v in ("n", "joint", "valid", "long"):
                    self.assertEqual(g["all"][k][v], sum(x[k][v] for x in g["bands"]))
                for name in ("all", "slow", "late"):
                    z = g[name][k]
                    self.assertLessEqual(z["joint"], z["hit"])
                    self.assertLessEqual(z["hit"], z["valid"])
                    self.assertEqual(z["answer"], z["only"] + z["valid"])
                    self.assertEqual(z["fp"], z["controlFP"] + z["early"])
                    for target in ("fp", "joint", "over", "under", "valid"):
                        self.assertEqual(
                            z[target] - g[name]["base"][target],
                            z["new_" + target] - z["lost_" + target],
                        )

    def test_baseline(self):
        prev = self.result["groups"]["Previo"]["all"]
        self.assertEqual(
            (prev["base"]["valid"], prev["base"]["joint"], prev["base"]["fp"]),
            (204, 82, 77),
        )
        self.assertEqual(prev["revision"]["joint"], 122)

    def test_replay(self):
        rows = load("Paridad364")
        replay = {d["key"] for d in rows}
        self.assertEqual(len(rows), len(replay))
        self.assertTrue(max(v["error"] for v in rows) < 1e-4)
        for k in ("Examen", "Replica", "Estres", "Factor"):
            seen = self.bank[k]
            self.assertTrue(
                {
                    r["key"] for r in seen if r["principal_side"] and not r["base_side"]
                }.issubset(replay)
            )
            self.assertGreaterEqual(len({r["key"] for r in seen} & replay), 3)

    def test_stages(self):
        for d in self.result["stages"].values():
            for nums in d.values():
                self.assertTrue(np.all(np.diff(nums) <= 0))
        for v in self.result["bootstrap"]["slow"].values():
            for limits in v.values():
                self.assertTrue(np.isfinite(limits).all() and limits[0] <= limits[1])

    def test_pairs(self):
        for name, table in self.result["ordering"].items():
            a = table["exploratory"]
            g = self.result["groups"][name]["all"]["principal"]
            self.assertEqual(table["total"], g["controls"])
            self.assertEqual(a["alarms"], g["controlFP"])
            self.assertEqual(a["joint"], g["joint"])
            self.assertLessEqual(a["jointWithAlarm"], a["both"])
            self.assertLessEqual(a["both"], a["alarms"])
            self.assertEqual(len(a["medianGap"]), 2)
            self.assertGreater(a["medianGap"][0], 0)

    def test_curves(self):
        for k in ("Examen", "Replica", "Estres", "Factor"):
            traces = load(k + "Curvas364")
            self.assertEqual(
                set(traces), {r["key"] for r in self.bank[k] if r["m_valid"] == "1.0"}
            )
            for curves in traces.values():
                x = np.array(list(curves.values()))
                self.assertTrue(x.shape == (3, 38) and np.isfinite(x).all())

    def test_codec(self):
        eq = defaultdict(set)
        with (a.HERE / "Extremos364.csv").open() as f:
            for r in csv.DictReader(f):
                self.assertEqual(r["equalFeed"], "False")
                eq[r["seed"], r["family"], r["light"]].add(
                    (r["feed_llega"], r["feed_detenida"])
                )
                if r["equalFile"] == "True":
                    self.assertEqual(int(r["differentFrames"]), 0)
                    self.assertEqual(r["risk_llega"], r["risk_detenida"])
        self.assertEqual(len(eq), 48)
        self.assertTrue(all(len(g) == 1 for g in eq.values()))
        self.assertEqual(len(compression()), 6)


if __name__ == "__main__":
    unittest.main()
