"""Regresión de la cobertura única con familias ficticias."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

import evaluar649
from pruebas_evaluar630 import example

from evaluar658 import BASE, evaluate, rank, save
from visor658 import prepare, read_stages, render


def fixture(start=10):
    banks = example(48, start)
    for _, m in banks.values():
        m[BASE] = m.pop("629")
        m["655T"] = m.pop("nuevo")
        m["656S"] = m[BASE].copy()
        m["657A"] = m[BASE].copy()
        m[BASE][::32] = 7.5
        m["655T"][::8] = 7.5
        m["656S"][::16] = 7.5
        m["657A"][::8] = 7.5
    banks["tono"][1]["657A"][1] = 7.6
    return banks


class FamilyTests(unittest.TestCase):
    def test_same_prior_rules_and_rank(self):
        banks = fixture()
        prev = {
            camera: (rows, {"641S" if k == BASE else k: v for k, v in models.items()})
            for camera, (rows, models) in banks.items()
        }
        old = evaluar649.evaluate({"fi": prev}, 20)
        current = evaluate({"fi": banks}, 20)
        d = current["decision"]
        self.assertEqual(rank(d), ["655T", "656S"])
        self.assertEqual(rank(d), evaluar649.rank(old["decision"]))
        for m in ("655T", "656S", "657A"):
            for key in (
                "balance",
                "balanceGeneral",
                "deltaU2IC95",
                "deltaU2GeneralIC95",
                "vetos",
            ):
                self.assertEqual(d[key][m], old["decision"][key][m])
        self.assertFalse(d["elegibles"]["657A"])
        self.assertIn(
            "maeComun648S", current["replicas"]["fi"]["base"]["modelos"]["655T"]
        )

    def test_unique_instead_of_summing_exposures(self):
        cases = {"prueba1": fixture(), "prueba2": fixture(100)}
        report = evaluate(cases, 20)
        stats = report["decision"]["familiasGeneral"]["655T"]
        self.assertEqual(stats["n"], 48)
        self.assertEqual(stats["sinCifraAntes"], 24)
        self.assertEqual(stats["recuperadasConAcierto"], 24)
        self.assertEqual(stats["recuperadasConTresAciertos"], 24)
        self.assertEqual(stats["tomasConAcierto"], 144)
        self.assertEqual(report["decision"]["deltaAciertosGeneral"]["655T"], 72)
        self.assertEqual(
            prepare(report)["familias"]["total"]["general"]["limite"]["655T"], stats
        )

    def test_false_recovery_and_corrected_existing_measurements(self):
        banks = example(12)
        for _, m in banks.values():
            m[BASE] = m.pop("629")
        a, b, c = [banks[k][1] for k in ("base", "tono", "deriva")]
        # 0 recuperada con un error, 1 solo error, 2 corrigió cifra previa,
        # 3 perdió cifra, 4 recuperada en tres, 5 ganó un FP pero no una llegada.
        a["nuevo"][0] = 7.5
        b["nuevo"][0] = 8
        a["nuevo"][16] = 8
        a[BASE][32] = 8
        a["nuevo"][32] = 7.5
        b[BASE][48] = 7.5
        for m in (a, b, c):
            m["nuevo"][64] = 7.5
        a["nuevo"][81] = 7
        data = evaluate({"x": banks}, 20)
        stats = data["decision"]["familiasGeneral"]["nuevo"]
        self.assertEqual(stats["n"], 6)
        self.assertEqual(stats["sinCifraAntes"], 4)
        self.assertEqual(stats["conCifra"], 4)
        self.assertEqual(stats["conAcierto"], 3)
        self.assertEqual(stats["gananAcierto"], 3)
        self.assertEqual(stats["pierdenAcierto"], 1)
        self.assertEqual(stats["recuperadasConAcierto"], 2)
        self.assertEqual(stats["recuperadasConTresAciertos"], 1)
        self.assertEqual(stats["recuperadasConErrorTambien"], 1)
        self.assertEqual(stats["nuevasSinAcierto"], 1)
        self.assertEqual(stats["pierdenCifra"], 1)
        self.assertEqual(data["decision"]["lector"], BASE)

    def test_wrong_order_and_alias(self):
        banks = fixture()
        for _, m in banks.values():
            m["641S"] = m.pop("655T")
        report = evaluate({"x": banks}, 20)
        self.assertEqual(rank(report["decision"]), ["641S", "656S"])
        self.assertEqual(prepare(report)["orden"], ["641S", "656S"])
        banks["tono"][0].reverse()
        with self.assertRaises(ValueError):
            evaluate({"x": banks}, 20)

    def test_csv_and_both_stages(self):
        a = {"x": fixture()}
        b = {"z": fixture(200)}
        first, second = evaluate(a, 20), evaluate(b, 20)
        second["adopcion"] = {
            "orden658": rank(first["decision"]),
            "elegido658": "655T",
            "lector": "655T",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            save(a, first, root)
            self.assertEqual(render(root).name, "Capilar658.html")
            save(b, second, root, 659)
            self.assertEqual(read_stages(root)["adopted"]["lector"], "655T")
            with (root / "Familias659.csv").open() as f:
                row = next(
                    r
                    for r in csv.DictReader(f)
                    if r["replica"] == "total"
                    and r["origen"] == "general"
                    and r["tramo"] == "todas"
                    and r["lector"] == "655T"
                )
            self.assertEqual(row["recuperadasConAcierto"], "12")
            with (root / "Cambios659.csv").open() as f:
                self.assertIn(BASE, next(csv.reader(f)))
            page = render(root)
            self.assertEqual(page.name, "Capilar659.html")
            content = page.read_text()
            payload = content.split('id="report">')[1].split("</script>")[0]
            self.assertEqual(
                json.loads(payload)["confirmation"]["familias"], second["familias"]
            )
            self.assertNotIn("641S", content)
            self.assertEqual(render(root, root / "otro.html").read_text(), content)
            second["adopcion"]["lector"] = "657A"
            save(b, second, root, 659)
            with self.assertRaises(ValueError):
                render(root)

    def test_invalid_stats(self):
        report = evaluate({"a": fixture()}, 20)
        report["familias"]["a"]["general"]["todas"]["655T"]["tomasConCifra"] += 1
        with self.assertRaises(ValueError):
            prepare(report)


if __name__ == "__main__":
    unittest.main()
