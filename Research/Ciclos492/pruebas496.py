"""Pruebas portátiles sobre el archivo de observaciones y los modelos congelados."""

from collections import Counter, defaultdict
import csv
import json
import unittest

from evidencia495 import META, INPUT
from evaluar496 import ARCHIVE, METHODS, check, compute
from incertidumbre495 import load, LABELS
from lector496 import verify
from metricas496 import compare, mark, band, criteria, TAGS, OMIT
from politica496 import decide
from rutas496 import HERE


class PruebaLectura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [json.loads(s) for s in ARCHIVE.read_text().splitlines()]
        cls.data = json.loads((HERE / "Resultados496.json").read_text())["conjunto"]

    def test_integridad(self):
        verify(archive=True)
        check(self.rows)
        self.assertTrue(set(INPUT).isdisjoint(META))

    def test_disjuntos(self):
        card = json.loads((HERE / "nube/matrices.json").read_text())
        b = card["seeds"]
        splits = [
            b["entrena"],
            b["verifica"],
            load()["fit"],
            load()["calibrate"],
            list(range(31045001, 31045017)),
        ]
        splits.extend({r["seed"] for r in self.rows if r["tag"] == t} for t in TAGS)
        self.assertEqual(list(map(len, splits)), [387, 85, 48, 64, 16, 32, 32, 32])
        self.assertEqual(len(set().union(*splits)), sum(map(len, splits)))
        counts = Counter(r["seed"] for r in self.rows)
        self.assertEqual(set(counts.values()), {9})

    def test_umbral_y_tiempo(self):
        out = dict(t=7.25, side=-1, at=10.0)
        for v, y in ((7.75, 0), (7.749, 1)):
            self.assertEqual(mark(dict(T=v, start=0), out)["hit"], y)
        self.assertEqual(mark(dict(T=8.0, start=0), out)["wrong"], 1)
        late = dict(out, t=None, side=1)
        self.assertEqual(mark(dict(T=8.0, start=2.0), late)["correctLong"], 1)
        self.assertEqual(mark(dict(T=8.0, start=2.0001), late)["early"], 1)
        for case in ("nula", "detenida"):
            for p in (out, late):
                self.assertEqual(mark(dict(T=None, case=case), p)["fp"], 1)
        self.assertTrue(band({"T": 7.5}) and band({"T": 8.5}))
        self.assertFalse(band({"T": 8.51}) or band({"T": None}))
        self.assertIsNone(decide({"valid": False})["496"])

    def test_metamorfica(self):
        for r in self.rows[::12]:
            changed = dict(r, **dict.fromkeys(META, None))
            for field in (
                "496",
                "496T",
                "489T",
                "490",
                "risk",
                "windows",
                "tissue",
                "reason",
                *OMIT,
            ):
                self.assertEqual(decide(dict(changed))[field], r[field])
            alt = compute(changed)
            for field in (
                "496",
                "496T",
                "489T",
                "490",
                "risk",
                "windows",
                "tissue",
                "reason",
                *OMIT,
            ):
                self.assertEqual(alt[field], r[field])

    def test_cruce_no_es_emision(self):
        for r in self.rows:
            w = r["windows"]
            if w["time"] is not None:
                self.assertAlmostEqual(w["time"], w["candidate"])
                self.assertAlmostEqual(w["confirmedAt"], w["delay"] + w["candidate"])
                self.assertGreaterEqual(w["firstFrameAt"] + 1e-7, w["confirmedAt"])
                self.assertLess(w["firstFrameAt"] - w["confirmedAt"], 0.500001)
            if r["496"] and not r["489T"]:
                self.assertTrue(r["tracked"])
                self.assertEqual(r["496"]["side"], r["tissue"]["side8"])
                self.assertAlmostEqual(r["496"]["at"] - r["origin"], 9.9)
                self.assertIsNone(r["sinAmpliar"])
            if r["489T"] and r["489T"]["side"] == -1:
                self.assertLessEqual(abs(r["496T"]["t"] - r["489T"]["t"]), 0.480001)
            if r["valid"]:
                self.assertLessEqual(0, r["risk"]["low"])
                self.assertLessEqual(r["risk"]["low"], r["risk"]["high"])
                self.assertLessEqual(r["risk"]["high"], 10)
                self.assertLessEqual(set(r["risk"]["options"]), set(LABELS))

    def test_colisiones_bgr(self):
        groups = defaultdict(list)
        for r in self.rows:
            groups[r["sha"]].append(r)
        pairs = [q for q in groups.values() if len(q) > 1]
        self.assertEqual(len(pairs), 4)
        pairs.append(
            [
                r
                for r in self.rows
                if r["seed"] == 31048001
                and r["crf"] == 28
                and r["case"] in ("llega", "detenida")
            ]
        )
        self.assertEqual(len({r["sha"] for r in pairs[-1]}), 2)
        for a, b in pairs:
            self.assertEqual({a["case"], b["case"]}, {"llega", "detenida"})
            for k in (*METHODS, *OMIT):
                self.assertEqual(bool(a[k]), bool(b[k]), k)
                if a[k]:
                    self.assertEqual(a[k]["side"], b[k]["side"])
                    self.assertAlmostEqual(a[k]["t"] or 0, b[k]["t"] or 0, places=4)

    def test_resumen(self):
        for k in METHODS:
            a = self.data["groups"]["total"][k]
            self.assertEqual(compare(self.rows, k), a)
            self.assertEqual(a["positive"], 288)
            self.assertEqual(a["control"], 576)
            self.assertEqual(a["useful"], a["hit"] + a["correctLong"])
            self.assertEqual(
                a["anyPositive"],
                a["point"] + a["wrong"] + a["correctLong"] + a.get("early", 0),
            )
        self.assertEqual(criteria(self.data), self.data["criteria"])
        with (HERE / "Comparacion496.csv").open() as f:
            rec = list(csv.DictReader(f))
        self.assertEqual([q["key"] for q in rec], [r["key"] for r in self.rows])
        self.assertEqual(
            sum(int(q["useful496"]) for q in rec),
            self.data["groups"]["total"]["496"]["useful"],
        )

    def test_revision_prospectiva(self):
        from verificar496 import verify_revision, build, summary

        verify_revision()
        held = build([dict(r) for r in self.rows if r["tag"] != "examen"])
        data = json.loads((HERE / "Revision496.json").read_text())
        self.assertEqual(len(held), 576)
        self.assertEqual(len({r["seed"] for r in held}), 64)
        for k, v in summary(held).items():
            self.assertEqual(data["confirmacion"][k], v)
        self.assertTrue(
            all(c["tag"] != "examen" for c in data["confirmacion"]["added"])
        )

    def test_mismo_instante(self):
        from retardo496 import knowledge, matched

        a = json.loads((HERE / "Retardo496.json").read_text())["conjunto"]
        g = [r for r in self.rows if band(r)]
        q = knowledge(g)
        self.assertEqual(q, a["at8"]["band"])
        self.assertEqual([x["delay"] for x in q["programmed"]], [0, 0.5, 1, 1.5])
        self.assertEqual(len({x["positive"] for x in q["programmed"]}), 1)
        for j in range(4):
            errors = [
                (r["dual"]["at8"][j] - float(r["T"] <= 8.0)) ** 2
                for r in g
                if r["valid"]
            ]
            self.assertAlmostEqual(
                sum(errors) / len(errors), q["programmed"][j]["brier"]
            )
        self.assertEqual(matched(self.rows), a["matches"]["all"])
        for x in a["matches"]["all"].values():
            self.assertEqual(x["n"], x["ordered"] + x["opposite"] + x["tie"])

    def test_historial(self):
        from actualizar496 import audit, predictions

        data = json.loads((HERE / "Evolucion496.json").read_text())
        self.assertEqual(audit(self.rows), data)
        c = json.loads((HERE / "Actualizacion496.json").read_text())
        rows = [r for r in self.rows if r["valid"]][:10]
        a = predictions(rows, c["weights"])
        b = predictions(
            [{"dual": {"at8": [*r["dual"]["at8"][:2], 0.0, 0.999]}} for r in rows],
            c["weights"],
        )
        for k in a:
            self.assertTrue((a[k][:, :2] == b[k][:, :2]).all())
            self.assertTrue(((a[k] >= 0) & (a[k] <= 1)).all())

    def test_referencia_y_cifras(self):
        from referencia496 import reference

        d = reference(self.rows)
        self.assertEqual(d, json.loads((HERE / "Referencia496.json").read_text()))
        self.assertEqual(d["reference"], "496")
        self.assertFalse(d["clinicalUse"])
        t = d["numeric"]["total"]["496"]
        self.assertEqual(t["allNumbers"], 73)
        self.assertEqual(t["numericLate"], 21)
        self.assertEqual(t["strictNumbers"], 42)
        self.assertEqual(t["claimsCorrect"], 12)
        self.assertEqual(t["realNumbers"] + t["numericControls"], t["allNumbers"])
        self.assertGreater(
            t["maeAllActual"], self.data["groups"]["total"]["496"]["mae"]
        )

    def test_alertas_y_paridad(self):
        from casos496 import audit

        self.assertEqual(
            audit(self.rows), json.loads((HERE / "Casos496.json").read_text())
        )
        p = json.loads((HERE / "Paridad496.json").read_text())
        self.assertEqual(p["tested"], len(p["cases"]))
        self.assertEqual(p["tested"], 43)
        seen = {r["key"]: r for r in self.rows}
        for u in p["cases"]:
            self.assertEqual(u["reason"], seen[u["key"]]["reason"])
            self.assertLess(max(u["signals"], u["time"]), 1e-4)

    def test_no_compensar_falsos(self):
        for ref in ("478R", "484R", "489T", "490"):
            ones = sum(
                mark(r, r["496"])["fp"] and not mark(r, r[ref])["fp"] for r in self.rows
            )
            self.assertEqual(ones, self.data["safety"]["496"][ref]["new_fp"])
        self.assertEqual(compare(self.rows, "496T", "489T")["new_fp"], 0)


if __name__ == "__main__":
    unittest.main()
