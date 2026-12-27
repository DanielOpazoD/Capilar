"""Auditoría portátil. Ejecutar con Python y NumPy sin el indicador -O."""

import csv
import json
import unittest
from collections import defaultdict

import numpy as np

from metricas376 import READERS, REFS, load, main, mark
from verificar374 import HERE, digest, verify


class Control(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load("Evaluacion376.csv")
        cls.results = json.loads((HERE / "Resultados376.json").read_text())

    def test_inmutabilidad(self):
        stamp = json.loads((HERE / "Sello376.json").read_text())
        for name, ref in stamp.items():
            if not name.startswith("../"):
                self.assertEqual(digest(HERE / name), ref)

    def test_nube(self):
        card = verify()
        self.assertEqual(card["steps"], 14400)
        self.assertEqual(card["restoration"]["serviceDelta"], 0)
        self.assertEqual(card["restoration"]["roleDelta"], 0)
        for i in range(8):
            with np.load(
                HERE / "nube/pesos" / f"color{i}.npz", allow_pickle=False
            ) as f:
                self.assertTrue(all(np.isfinite(f[k]).all() for k in f))

    def test_recalculo(self):
        self.assertEqual(main(), self.results)

    def test_separacion(self):
        groups = {
            "examen": range(29201001, 29201021),
            "replica": range(29202001, 29202021),
            "estres": range(29204001, 29204101),
        }
        for tag, seeds in groups.items():
            ids = [int(r["seed"]) for r in self.rows if r["tag"] == tag]
            self.assertEqual(set(ids), set(seeds))
            self.assertTrue(
                all(ids.count(k) == (2 if tag == "estres" else 16) for k in seeds)
            )

    def test_identidad(self):
        outputs = defaultdict(set)
        for r in self.rows:
            outputs[r["sha"]].add((r["final_side"], r["final_t"]))
        self.assertEqual(len(outputs), self.results["unique"])
        self.assertTrue(all(len(v) == 1 for v in outputs.values()))

    def test_fronteras(self):
        row = {
            "T": "8",
            "start": "2",
            "final_side": "1",
            "final_at": "10",
            "final_t": "",
        }
        self.assertEqual(mark(row, "final")["long"], 1)
        self.assertEqual(mark(dict(row, final_at="9.99"), "final")["early"], 1)
        self.assertEqual(mark(dict(row, T=""), "final")["controlFP"], 1)
        self.assertEqual(mark(dict(row, final_t="8.50"), "final")["joint"], 0)
        self.assertEqual(mark(dict(row, final_t="8.49"), "final")["joint"], 1)
        self.assertEqual(mark(dict(row, T="7.99"), "final")["over"], 1)

    def test_alarmas(self):
        with (HERE / "Alertas376.csv").open() as f:
            alerts = list(csv.DictReader(f))
        for k in READERS:
            for field in ("controlFP", "early", "under", "over"):
                self.assertEqual(
                    {r["key"] for r in alerts if r[k] == field},
                    {r["key"] for r in self.rows if r["stats"][k].get(field)},
                )

    def test_politica(self):
        for r in self.rows:
            if r["decision"] in ("prolongado", "nueva cifra"):
                self.assertFalse(r["revisada_side"])
                self.assertEqual(r["valid"], "1")
                self.assertAlmostEqual(float(r["final_at"]), float(r["origin"]) + 9.9)
            if r["decision"] == "prolongado":
                self.assertGreaterEqual(float(r["joint"]), 0.5)
                self.assertEqual(r["final_side"], "1")
                self.assertFalse(r["final_t"])
            if r["decision"] == "ajuste":
                self.assertEqual(r["final_side"], r["revisada_side"])
                self.assertEqual(float(r["final_at"]), float(r["revisada_at"]))

    def test_curvas(self):
        d = json.loads((HERE / "Curvas376.json").read_text())
        self.assertEqual(set(d), {r["key"] for r in self.rows})
        for series in d.values():
            self.assertEqual(set(series), {"prior", "target", "central", "multi"})
            for a in series.values():
                self.assertEqual(len(a), 38)
                self.assertTrue(np.isfinite(a).all())

    def test_paridad(self):
        logs = json.loads((HERE / "Paridad376.json").read_text())
        ids = {r["key"] for r in logs}
        self.assertEqual(len(ids), len(logs))
        self.assertTrue(all(x["delta"] < 1e-4 for x in logs))
        for r in self.rows:
            if r["decision"] in (
                "prolongado",
                "nueva cifra",
                "duración contradictoria",
            ):
                self.assertIn(r["key"], ids)

    def test_relevo(self):
        rules = self.results["gate"]
        self.assertEqual(
            rules["passed"], all(v for k, v in rules.items() if k != "passed")
        )
        for tag in ("examen", "replica", "estres"):
            rs = [r for r in self.rows if r["tag"] == tag]
            ok = all(
                not r["stats"]["final"].get(k)
                or all(r["stats"][m].get(k) for m in REFS)
                for k in ("over", "under", "fp")
                for r in rs
            )
            self.assertEqual(ok, rules[tag])


if __name__ == "__main__":
    unittest.main()
