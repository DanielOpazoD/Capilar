"""Auditoría reproducible sin PyTorch, OpenCV ni películas. Ejecutar sin -O."""

import csv
import json
import unittest
from hashlib import sha256

import numpy as np

import confirmar370 as second
import metricas370 as first
from panel370 import margins


def load(k):
    return json.loads((first.HERE / (k + ".json")).read_text())


class Laboratorio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.banks = [first.read(), second.records()]
        cls.scores = [first.main(), second.main()]

    def test_sellado(self):
        for code in ("370", "370R"):
            for name, expected in load("Sello" + code).items():
                if not name.startswith("../"):
                    self.assertEqual(
                        sha256((first.HERE / name).read_bytes()).hexdigest(), expected
                    )

    def test_entrenamiento(self):
        m = load("Entrenamiento367")
        self.assertEqual(
            [m[k] for k in ("total", "used", "hands", "pairs")], [2164, 2160, 202, 680]
        )
        nets = m["training"] + load("Barajado368")["training"]
        self.assertEqual(len(nets), 9)
        for n in nets:
            self.assertEqual(len(n["loss"]), 34)
            self.assertTrue(np.isfinite(n["loss"]).all())
            with np.load(
                first.HERE / f"pesos/{n['arm']}{n['seed']}.npz", allow_pickle=False
            ) as f:
                self.assertTrue(all(np.isfinite(f[k]).all() for k in f))

    def test_identidad(self):
        a, b = self.banks
        for k in ("sha", "seed", "key"):
            self.assertFalse({r[k] for r in b} & {r[k] for r in a})
        self.assertEqual(len(a), 4744)
        self.assertEqual(len(b), 520)
        for rows in (a[:840], b):
            by_sha = {}
            for r in rows:
                val = [r["candidato_" + k] for k in ("side", "at", "t")]
                self.assertEqual(by_sha.setdefault(r["sha"], val), val)

    def test_cortes(self):
        r = {"T": "8", "start": "2", "model_t": "", "model_at": "10", "model_side": "1"}
        a = first.mark(r, "model")
        self.assertEqual(a["long"], 1)
        self.assertEqual(a.get("valid", 0), 0)
        self.assertEqual(first.mark(dict(r, model_at="9.95"), "model")["early"], 1)
        self.assertEqual(first.mark(dict(r, T=""), "model")["controlFP"], 1)
        self.assertEqual(first.mark(dict(r, T="7.99"), "model")["over"], 1)
        self.assertEqual(
            first.mark(dict(r, T="6.5", model_side="-1", model_t="6"), "model")[
                "joint"
            ],
            0,
        )
        self.assertEqual(
            first.mark(dict(r, T="6.5", model_side="-1", model_t="6.01"), "model")[
                "joint"
            ],
            1,
        )

    def test_estadisticas(self):
        for res in self.scores:
            for z in res["groups"].values():
                for k, v in z["slow"].items():
                    self.assertEqual(v["valid"] + v["only"], v["answer"])
                    self.assertLessEqual(v["joint"], v["hit"])
                    for field in ("valid", "joint", "long", "n", "answer"):
                        self.assertEqual(
                            v[field], z["target"][k][field] + z["late"][k][field]
                        )
                    for f in ("joint", "valid", "fp", "under", "over"):
                        self.assertEqual(
                            v[f] - z["slow"]["base"][f], v["new_" + f] - v["lost_" + f]
                        )
            for k, sections in res["bootstrap"]["slow"].items():
                for lo, hi in sections.values():
                    self.assertTrue(np.isfinite([lo, hi]).all() and lo <= hi)

    def test_alertas(self):
        for suffix, rr in zip(("370", "370R"), self.banks, strict=True):
            with (first.HERE / f"Alarmas{suffix}.csv").open() as f:
                errors = list(csv.DictReader(f))
            for k in rr[0]["stats"]:
                for field in ("controlFP", "early", "under", "over"):
                    self.assertEqual(
                        {r["key"] for r in errors if r[k] == field},
                        {r["key"] for r in rr if r["stats"][k].get(field)},
                    )

    def test_paridad(self):
        for suffix, rr, mode in (
            ("370", self.banks[0][:840], "candidato"),
            ("370R", self.banks[1], "revisada"),
        ):
            logs = load("Paridad" + suffix)
            seen = {v["key"] for v in logs}
            self.assertEqual(len(logs), len(seen))
            self.assertTrue(all(v["error"] < 1.0e-4 for v in logs))
            for r in rr:
                if r[mode + "_side"] and r[mode + "_side"] != r["base_side"]:
                    self.assertIn(r["key"], seen)

    def test_curvas(self):
        for suffix, rr in (("370", self.banks[0][:840]), ("370R", self.banks[1])):
            d = load("Curvas" + suffix)
            self.assertEqual(set(d), {r["key"] for r in rr})
            for r in rr:
                for k, arr in d[r["key"]].items():
                    self.assertEqual(len(arr), 38)
                    self.assertTrue(np.isfinite(arr).all())
                    self.assertAlmostEqual(np.mean(arr[-3:]), float(r["final_" + k]))

    def test_margenes(self):
        for version, rr in (("370", self.banks[0][:840]), ("370R", self.banks[1])):
            curves = load("Curvas" + version)
            for tags in (("examen", "replica"), ("estres",)):
                data = margins([r for r in rr if r["tag"] in tags], curves)
                for group in ("late", "short", "stop"):
                    for model in data.values():
                        p = model[group]
                        self.assertLessEqual(
                            p["both"], min(p["pending"], p["finished"])
                        )
                        self.assertLessEqual(max(p["pending"], p["finished"]), p["n"])
                    for f in ("pending", "finished", "both"):
                        self.assertLessEqual(
                            data["robust"][group][f], data["both"][group][f]
                        )
                        for model in ("simple", "pares"):
                            self.assertLessEqual(
                                data["both"][group][f], data[model][group][f]
                            )
                self.assertEqual(data["target"]["stop"]["both"], 0)
                if version == "370R" and len(tags) == 2:
                    self.assertEqual(
                        [data[x]["late"]["both"] for x in ("target", "both", "robust")],
                        [36, 10, 0],
                    )

    def test_etapas(self):
        with (first.HERE / "Etapas367.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 342)
        prev = {r["key"]: r for r in self.banks[0][840:]}
        for r in rows:
            a, b = prev[r["key"]], prev[r["stop"]]
            self.assertEqual((a["case"], b["case"]), ("llega", "detenida"))
            self.assertEqual(a["sha"] == b["sha"], False)
            self.assertTrue(float(r["truth"]) > 0 and float(r["amp"]) > 0)

    def test_decision(self):
        for res in self.scores:
            gate = res["gate"]
            self.assertEqual(
                gate["passed"], all(v for k, v in gate.items() if k != "passed")
            )
            for g in res["groups"].values():
                for v in g["all"].values():
                    self.assertEqual(v["fp"], v["early"] + v["controlFP"])
            for v in res["contrast"].values():
                for m in v["methods"].values():
                    self.assertTrue(0 <= m["auc"] <= 1)
                    self.assertLessEqual(m["fpAtLimit"], 0.0125 * v["n"])

    def test_legacy(self):
        prev = self.banks[0][840:]
        self.assertEqual(len(prev), 3904)
        for k, n in (("base", 140), ("principal", 82)):
            self.assertEqual(first.tally(prev, k)["fp"], n)


if __name__ == "__main__":
    unittest.main()
