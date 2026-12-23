"""Reproducción portátil a partir de tablas y pesos congelados."""

import json
import unittest
from hashlib import sha256

from diagnostico352 import main as diagnostics
from evaluar352 import main
from puntuacion352 import MODES, ROOT, read, score


class Reproducir(unittest.TestCase):
    def test_boundaries(self):
        r = {"T": "8", "start": "2", "m_t": "7.5", "m_side": "-1", "m_at": "10"}
        self.assertEqual(score(r, "m")["hit"], 0)
        self.assertEqual(score(r, "m")["under"], 1)
        self.assertEqual(score(dict(r, m_at="9.9"), "m")["early"], 1)
        self.assertEqual(score(dict(r, T=""), "m")["controlFP"], 1)
        self.assertEqual(score(dict(r, m_t="8", m_side="1"), "m")["joint"], 1)
        self.assertEqual(score(dict(r, m_t="8", m_side="0"), "m")["joint"], 0)
        self.assertFalse(score(dict(r, m_t=""), "m"))

    def test_signature(self):
        seal = json.loads((ROOT / "Sello352.json").read_text())
        self.assertEqual(sum(k.startswith("pesos/") for k in seal), 15)
        for path, digest in seal.items():
            if not path.startswith("../"):
                self.assertEqual(
                    sha256((ROOT / path).read_bytes()).hexdigest(), digest, path
                )
        history = json.loads((ROOT / "Entrenamiento350.json").read_text())
        self.assertEqual(len({(r["group"], r["seed"]) for r in history}), 15)
        for r in history:
            self.assertIn(r["epoch"], range(5, 51, 5))

    def test_design(self):
        d = json.loads((ROOT / "Auditoria348.json").read_text())
        self.assertEqual(sum(v["videos"] for v in d.values()), 2800)
        self.assertEqual(sum(v["verified"] for v in d.values()), 800)
        for v in d.values():
            for k in ("family", "band"):
                self.assertEqual(len(set(v[k].values())), 1)
        for k in ("light", "crf"):
            self.assertFalse(
                (set(d["ajuste"][k]) | set(d["cal"][k]))
                & (set(d["examen"][k]) | set(d["replica"][k]))
            )

    def test_collision(self):
        d = json.loads((ROOT / "Caso348.json").read_text())
        a, b = d["videos"]
        self.assertEqual(a["sha"], b["sha"])
        self.assertNotEqual(a["feed"], b["feed"])
        self.assertNotEqual(a["T"], b["T"])
        self.assertEqual(len(d["differentFrames"]), 22)
        self.assertEqual(
            next(r["frames"] for r in d["compression"] if r["crf"] == a["crf"]), 0
        )
        banks = json.loads((ROOT / "Auditoria348.json").read_text())
        self.assertEqual(banks["ajuste"]["collisions"][0]["sha"], a["sha"])
        self.assertTrue(
            all(not banks[k]["collisions"] for k in ("cal", "examen", "replica"))
        )

    def test_secondary(self):
        c = diagnostics()
        self.assertEqual(c["steps"]["recuperacion"]["intentos"], 400)
        self.assertEqual(c["steps"]["control"]["intentos"], 300)
        self.assertGreater(c["paired"]["hands"], 0)
        light = c["light"]
        self.assertEqual(light["original"]["common"], light["flat"]["common"])
        for group in light.values():
            self.assertEqual(group["readers"]["base"]["n"], 64)
            self.assertEqual(group["readers"]["base"]["controls"], 48)

    def test_profiles(self):
        proof = json.loads((ROOT / "Paridad352.json").read_text())
        self.assertGreaterEqual(len({d["key"] for d in proof}), 14)
        self.assertTrue(all(r["maxError"] < 0.0001 for r in proof))
        for prefix in ("Examen", "Replica"):
            rows = read(prefix + "352.csv")
            c = json.loads((ROOT / (prefix + "Curvas352.json")).read_text())
            self.assertEqual(set(c), {r["key"] for r in rows if r["valid"] == "True"})
            for v in c.values():
                self.assertTrue(
                    len(v["zona"]) == 13 and all(len(y) == 38 for y in v["zona"])
                )
                self.assertTrue(
                    all(
                        len(v[k]) == 38
                        for k in ("pred", "verdad", "visible", "forma", "perfil")
                    )
                )

    def test_scores(self):
        r = main()
        g = r["groups"]
        self.assertEqual(g["nuevo"]["base"]["n"], 400)
        self.assertEqual(g["nuevo"]["base"]["controls"], 300)
        for group in g.values():
            for k in MODES:
                a, m = group["base"], group[k]
                self.assertEqual(m["false"], m["controlFP"] + m["early"])
                self.assertLessEqual(m["joint"], m["hit"])
                self.assertLessEqual(m["hit"], m["valid"])
                for n in ("joint", "false", "large", "over", "under"):
                    self.assertEqual(m[n] - a[n], m["added_" + n] - m["lost_" + n])
                if k in ("mezcla", "filtro"):
                    self.assertEqual(
                        m["added_false"] + m["added_over"] + m["added_under"], 0
                    )
                if k == "mezcla":
                    self.assertEqual(m["valid"], a["valid"])
                    self.assertEqual(m["false"], a["false"])
                    self.assertEqual(m["ambiguous"], a["ambiguous"])
        for m in MODES:
            for k in ("joint", "valid", "n"):
                self.assertEqual(
                    sum(g["b" + str(i)][m][k] for i in range(5)), g["nuevo"][m][k]
                )
        for d in r["clocks"].values():
            c = d["clocks"]["constante"]
            self.assertEqual(c["direction"], 0)
            self.assertEqual(c["amplitude"]["mad"], 0.0)
            self.assertGreater(c["sensitivity"]["mad"], 0.7)
        self.assertEqual(r["optical"]["linear"]["n"], 200)
        self.assertEqual(r["optical"]["linear"]["mad"], 0.0)


if __name__ == "__main__":
    unittest.main()
