"""Auditoría portátil sin videos privados ni modelos anteriores."""

import json
import unittest
from hashlib import sha256

import numpy as np

import evaluar358
import evaluar358r
from puntuacion358 import ROOT, read, score


def obj(f):
    return json.loads((ROOT / (f + ".json")).read_text())


class Audit(unittest.TestCase):
    def test_signatures(self):
        for name in ("Sello358", "Sello358R"):
            for k, v in obj(name).items():
                if not k.startswith("../"):
                    self.assertEqual(sha256((ROOT / k).read_bytes()).hexdigest(), v, k)
        self.assertEqual(len(obj("Entrenamiento355")), 6)

    def test_boundary(self):
        r = {
            "T": "8",
            "start": "4",
            "test_at": "12",
            "test_t": "7.75",
            "test_side": "-1",
        }
        self.assertEqual(score(r, "test")["under"], 1)
        self.assertEqual(score(r, "test")["joint"], 0)
        self.assertEqual(score(dict(r, test_side="1", test_t="8.5"), "test")["hit"], 0)
        self.assertEqual(score(dict(r, test_at="11.99"), "test")["early"], 1)
        self.assertEqual(score(dict(r, T=""), "test")["controlFP"], 1)
        self.assertEqual(score(dict(r, test_t=""), "test"), {})

    def test_design(self):
        d = obj("Auditoria354")
        self.assertEqual(sum(v["videos"] for v in d.values()), 1920)
        self.assertEqual(sum(v["series"] for v in d.values()), 480)
        for v in d.values():
            self.assertFalse(v["duplicates"])
        self.assertEqual(obj("Auditoria358R")["videosTotal"], 2560)
        self.assertEqual(len(obj("Auditoria358R")["sets"]["replica"]), 20)
        self.assertEqual(d["replica"]["family"], {"doble": 20})

    def test_collisions(self):
        data = {
            r["key"]: r
            for k in ("Control", "Transferencia")
            for r in read(k + "358R.csv")
        }
        collisions = obj("Colisiones358R")
        self.assertEqual(
            sum(len(g) - 1 for g in collisions.values()),
            2560 - obj("Auditoria358R")["hashes"],
        )
        for sha, g in collisions.items():
            rows = [data[r["key"]] for r in g]
            self.assertTrue(all(r["sha"] == sha for r in rows))
            self.assertEqual(len({r["feed"] for r in g}), len(g))
            for m in evaluar358r.MODES:
                self.assertEqual(len({r[m + "_side"] for r in rows}), 1)
                times = [float(r[m + "_t"] or -1) for r in rows]
                self.assertLess(max(times) - min(times), 0.0001)

    def test_compression(self):
        d = obj("Compresion358")
        pairs = list(obj("Colisiones358R").values())
        self.assertEqual({g[0]["light"] for g in pairs}, set(d["lights"]))
        for g in pairs:
            self.assertEqual({r["seed"] for r in g}, {d["seed"]})
            self.assertEqual({r["case"] for r in g}, {"llega", "detenida"})
            test = d["lights"][g[0]["light"]]
            self.assertGreater(test["before"]["frames"], 0)
            samples = {r["crf"]: r for r in test["encoded"]}
            self.assertEqual(len(samples), 6)
            self.assertGreater(samples[25]["frames"], 0)
            self.assertTrue(samples[g[0]["crf"]]["identical"])
            self.assertEqual(samples[g[0]["crf"]]["frames"], 0)

    def test_parity(self):
        for name, n in (("Paridad358", 16), ("Paridad358R", 8)):
            p = obj(name)
            self.assertGreaterEqual(len({r["key"] for r in p}), n)
            self.assertLess(max(r["maxError"] for r in p), 1e-4)
        rows = read("Control358R.csv") + read("Transferencia358R.csv")
        admissions = {
            r["key"]
            for r in rows
            if any(r[k + "_t"] for k in ("base", "principal", "revision"))
        }
        checked = obj("Paridad358R")
        self.assertTrue(admissions.issubset(r["key"] for r in checked))
        self.assertEqual(
            {r["key"] for r in rows if r["revision_t"]},
            {r["key"] for r in checked if r["emitted"]},
        )

    def test_reports(self):
        first = evaluar358.main()
        second = evaluar358r.main()
        for d, cohort in [(first, 480), (second, 320)]:
            for g in d["groups"].values():
                a = g["base"]
                for x in g.values():
                    self.assertLessEqual(x["joint"], x["hit"])
                    self.assertLessEqual(x["hit"], x["valid"])
                    self.assertEqual(x["false"], x["controlFP"] + x["early"])
                    for k in ("false", "joint", "large", "over", "under"):
                        self.assertEqual(x[k] - a[k], x["added_" + k] - x["lost_" + k])
            for m, x in d["groups"]["nuevo"].items():
                self.assertEqual(x["n"], cohort)
                self.assertEqual(x["controls"], cohort)
                self.assertEqual(
                    x["joint"],
                    sum(d["groups"]["nuevo_" + str(i)][m]["joint"] for i in range(5)),
                )
        self.assertEqual(
            first["groups"]["nuevo"]["principal"],
            second["groups"]["exploracion"]["principal"],
        )
        self.assertEqual(second["clock"]["clocks"]["constante"]["correct"], 0)
        self.assertEqual(second["clock"]["clocks"]["constante"]["drift"], 0)
        self.assertTrue(
            np.isfinite(second["bootstrap"]["lentos"]["revision"]["mae"]).all()
        )

    def test_series(self):
        for bank in ("Examen", "Replica", "Control", "Transferencia"):
            traces = obj(bank + "Curvas358")
            rows = read(bank + "358R.csv")
            self.assertEqual(
                set(traces), {r["key"] for r in rows if r["valid"] == "True"}
            )
            for v in traces.values():
                self.assertTrue(all(len(a) == 38 for a in v.values()))
                self.assertTrue(np.isfinite(np.array(list(v.values()))).all())


if __name__ == "__main__":
    unittest.main()
