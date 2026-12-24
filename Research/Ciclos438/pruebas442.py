"""Pruebas portables sin pesos del resto del proyecto ni videos."""

import csv
import json
import unittest

import numpy as np

from metricas442 import HERE, bootstrap, gate, mark, read, summarize


class Decision(unittest.TestCase):
    def test_empty(self):
        self.assertFalse(mark({"k_t": "", "k_side": "", "k_at": ""}, "k"))

    def test_cutoff(self):
        def assess(t, side, at=12):
            return mark(
                {
                    "start": 2,
                    "T": t,
                    "k_side": str(side),
                    "k_at": str(at),
                    "k_t": "7.5" if side == -1 else "",
                },
                "k",
            )

        self.assertTrue(assess("", 1)["controlFP"])
        self.assertTrue(assess(7, -1, 8.99)["early"])
        self.assertFalse(assess(7, -1, 9)["joint"])
        self.assertTrue(assess(7.001, -1)["joint"])
        self.assertTrue(assess(8, 1)["long"])
        self.assertTrue(assess(8, -1)["under"])
        self.assertTrue(assess(7.99, 1)["over"])


@unittest.skipUnless((HERE / "Evaluacion442.csv").exists(), "Banco aún cerrado")
class Reports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read()
        cls.report = json.loads((HERE / "Resultados442.json").read_text())

    def test_preserve(self):
        self.assertEqual(sum(bool(r["T"]) for r in self.rows), 384)
        self.assertEqual(sum(6 <= float(r["T"] or 0) < 8 for r in self.rows), 192)
        self.assertEqual(sum(r["case"] == "detenida" for r in self.rows), 384)
        self.assertEqual(len({r["seed"] for r in self.rows}), 48)

    def test_identical(self):
        instances = {}
        for r in self.rows:
            instances.setdefault(r["sha"], []).append(r)
        twins = [rr for rr in instances.values() if len(rr) == 2]
        self.assertEqual(
            len(twins),
            json.loads((HERE / "Pixeles442b.json").read_text())["summary"]["all"][
                "sameFile"
            ],
        )
        for a, b in twins:
            self.check_pair(a, b)

    def test_same_pixels(self):
        lut = {r["key"]: r for r in self.rows}
        for pair in json.loads((HERE / "Pixeles442b.json").read_text())["pairs"]:
            if pair["sameMovie"]:
                a, b = lut[pair["key"]], lut[pair["control"]]
                self.check_pair(a, b)
                self.assertEqual(a["final_side"], b["final_side"])
                self.assertAlmostEqual(
                    float(a["final_t"] or 0), float(b["final_t"] or 0), places=4
                )

    def check_pair(self, a, b):
        self.assertNotEqual(bool(a["T"]), bool(b["T"]))
        for k in ("conjunto_event", "conjunto_ended", "fit_cross", "fit_time"):
            self.assertAlmostEqual(float(a[k]), float(b[k]), places=4)

    def test_probabilities(self):
        for r in self.rows:
            if int(r["valid"]):
                states = [
                    float(r[k])
                    for k in (
                        "conjunto_P0",
                        "conjunto_Ps",
                        "conjunto_Pshort",
                        "conjunto_Plong",
                    )
                ]
                self.assertTrue(all(0 <= v <= 1 for v in states))
                self.assertAlmostEqual(sum(states), 1.0, places=5)
                self.assertTrue(0 <= float(r["timeFull"]) < 10)
                if r["final_side"] == "1":
                    self.assertFalse(r["final_t"])
                if r["final_t"]:
                    self.assertLess(float(r["final_t"]), 8)

    def test_parity(self):
        replays = json.loads((HERE / "Paridad442.json").read_text())
        ids = {r["key"] for r in replays if r["delta"] < 1e-4}
        self.assertEqual(len(ids), len(replays))
        for r in self.rows:
            if r["final_side"] or r["final_side"] != r["referencia_side"]:
                self.assertIn(r["key"], ids)

    def test_reproduce(self):
        self.assertEqual(self.report["both"], summarize(self.rows))
        self.assertEqual(self.report["bootstrap"], bootstrap(self.rows))
        self.assertEqual(self.report["gate"], gate(self.report))

    def test_risk(self):
        with (HERE / "Alertas442.csv").open() as f:
            alerts = list(csv.DictReader(f))
        for name in self.report["gate"]["risk"]:
            ids = {r["key"] for r in self.rows if r["tag"] == name}
            for k, v in self.report["gate"]["risk"][name].items():
                for flag, count in v.items():
                    self.assertEqual(
                        count,
                        sum(
                            r["key"] in ids
                            and r["method"] == "final"
                            and k in r["new_vs"].split(",")
                            and r["alert"] == flag
                            for r in alerts
                        ),
                    )

    def test_curves(self):
        traces = json.loads((HERE / "Curvas442.json").read_text())
        self.assertEqual({r["key"] for r in self.rows}, set(traces))
        for r in self.rows:
            if int(r["valid"]):
                q = traces[r["key"]]
                self.assertEqual(len(q["density"]), 38)
                self.assertAlmostEqual(sum(q["density"]), 1.0)
                self.assertTrue(np.isfinite(q["fit"]).all())
                self.assertEqual(len(q["gapTrace"]), 38)
                self.assertEqual(len(q["zones"]), 13)
                self.assertTrue(all(0 <= v <= 1 for v in q["zones"]))
                self.assertAlmostEqual(q["gapTrace"][30], float(r["conjunto_gap8"]))
                self.assertAlmostEqual(
                    np.mean(q["gapTrace"][-2:]), float(r["conjunto_gapEnd"])
                )
                self.assertTrue(all(0 <= v <= 1 for v in q["trace"]))


if __name__ == "__main__":
    unittest.main()
