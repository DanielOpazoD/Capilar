"""Pruebas portátiles de límites, comparaciones por identidad y recuentos."""

import json
import unittest
from hashlib import sha256

from comparar8 import summary as sensitivity
from contrastes346 import main as contrasts
from control8 import protect
from evaluar346 import ROOT, main, read, score


class Results(unittest.TestCase):
    def test_eight(self):
        first = {"side": -1, "at": 10, "t": 7.84}
        second = {"side": 1, "at": 10, "t": 8.05}
        self.assertIs(protect(first, second), first)
        self.assertIs(protect(second, first), second)
        same = dict(first, t=7.6)
        self.assertIs(protect(first, same), same)
        with self.assertRaises(ValueError):
            protect(first, None)
        with self.assertRaises(ValueError):
            protect(first, dict(second, at=12))
        data = sensitivity()
        self.assertEqual(data["archivo"]["fecha"]["added_over"], 20)
        for g in ("principal", "archivo", "examen", "replica"):
            self.assertEqual(data[g]["protegido"]["changed"], 0)
            self.assertEqual(data[g]["protegido"]["added_false"], 0)

    def test_freeze(self):
        # El ZIP portátil no incluye las dependencias del lector 334R.
        seal = json.loads((ROOT / "Sello346.json").read_text())
        self.assertEqual(sum(k.startswith("pesos/") for k in seal), 8)
        for k, v in seal.items():
            if not k.startswith("../"):
                self.assertEqual(sha256((ROOT / k).read_bytes()).hexdigest(), v, k)

    def test_pairs(self):
        d = contrasts()
        for key in ("luz", "base"):
            x = d[key]
            self.assertEqual(x["pairs"]["n"], 100)
            for part in (x["byLimit"].values(), x["byTime"]):
                self.assertEqual(sum(z["above"] for z in part), x["pairs"]["above"])
                self.assertTrue(all(z["n"] == 20 for z in part))
        for item in json.loads((ROOT / "Curvas346.json").read_text()).values():
            self.assertTrue(
                all(
                    len(item[k]) == 38
                    for k in ("target", "visible", "predicted", "reference", "residual")
                )
            )
        self.assertEqual(d["trapVsStrict"]["n"], 200)

    def test_individual(self):
        archive = json.loads((ROOT / "Paridad346.json").read_text())
        self.assertEqual(len({a["key"] for a in archive}), 12)
        self.assertEqual(max(a["maxError"] for a in archive) < 0.0001, True)

    def sample(self, t=7.75, truth=7.75, side=-1, at=10):
        return score(
            {
                "T": str(truth),
                "start": "1",
                "x_t": str(t),
                "x_side": str(side),
                "x_at": str(at),
            },
            "x",
        )

    def test_boundaries(self):
        self.assertTrue(self.sample()["joint"])
        self.assertTrue(self.sample(t=8, truth=8, side=1)["joint"])
        self.assertEqual(self.sample(t=8, truth=8.5, side=1)["joint"], 0)
        self.assertEqual(self.sample(t=8, truth=8, side=0)["joint"], 0)
        self.assertEqual(self.sample(t=7.9, truth=8)["under"], 1)
        self.assertEqual(self.sample(t=8, side=1)["over"], 1)
        self.assertTrue(self.sample(at=8.74)["early"])
        self.assertTrue(self.sample(at=8.75)["valid"])
        self.assertTrue(self.sample(truth="")["false"])
        self.assertFalse(self.sample(t=""))

    def test_design(self):
        audit = json.loads((ROOT / "Auditoria344.json").read_text())
        self.assertEqual(sum(v["hands"] for v in audit.values()), 400)
        self.assertEqual(sum(v["videos"] for v in audit.values()), 2000)
        for k in ("light", "crf"):
            self.assertFalse(
                set(audit["examen"][k])
                & (set(audit["ajuste"][k]) | set(audit["cal"][k]))
            )
        for v in audit.values():
            self.assertEqual(v["uniquePrefixes"], v["hands"])
            self.assertEqual(len(set(v["band"].values())), 1)
            self.assertEqual(len(set(v["family"].values())), 1)

    def test_decisions(self):
        results = main()
        groups = results["groups"]
        for group in groups.values():
            b = group["base"]
            self.assertEqual(group["fecha"]["valid"], b["valid"])
            for name, m in group.items():
                self.assertLessEqual(m["joint"], m["hit"])
                self.assertLessEqual(m["hit"], m["valid"])
                self.assertEqual(m["false"], m["controlFP"] + m["early"])
                for k in ("joint", "false", "large"):
                    self.assertEqual(m[k] - b[k], m["added_" + k] - m["lost_" + k])
                if name in ("estricto", "fecha"):
                    self.assertEqual(m["added_false"], 0)
        for m in ("base", "fecha", "estricto", "amplio", "libre"):
            self.assertEqual(
                groups["principal"][m]["joint"],
                sum(v[m]["joint"] for v in results["bands"]),
            )
            self.assertEqual(groups["principal"][m]["n"], 100)
            self.assertEqual(groups["principal"][m]["controls"], 200)
        for r in read("Examen346.csv") + read("Archivo346.csv"):
            if not r["base_t"]:
                self.assertFalse(r["estricto_t"])
            if r["base_t"]:
                self.assertEqual(r["estricto_t"], r["amplio_t"])
            if r["estricto_t"]:
                self.assertEqual(r["base_at"], r["estricto_at"])


if __name__ == "__main__":
    unittest.main()
