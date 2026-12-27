"""Casos inventados. Con entorno.sh activo, ejecutar $P -B -m unittest pruebas_evaluar649."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

import evaluar642
from evaluar649 import BASE, evaluate, rank, save
from pruebas_evaluar630 import example
from visor649 import prepare, read_stages, render

ALT = "Reloj A"


def fixture(start=10, n=48):
    # Cada familia tiene ocho observaciones. Las pares son del grupo general.
    banks = example(n, start)
    for _, m in banks.values():
        m[BASE] = m.pop("629")
        m[ALT] = m.pop("nuevo")
    return banks


def winning(start=10):
    banks = fixture(start)
    for _, m in banks.values():
        m[BASE][::32] = 7.5
        m[ALT][::8] = 7.5
    return banks


def run(banks):
    return evaluate({"a": banks}, 50)


def reasons(d, m=ALT):
    return {k for row in d["vetos"][m] for k in row["motivos"]}


class PromotionTests(unittest.TestCase):
    def test_global_equivalence_with_642_and_general_counts(self):
        banks = winning()
        old = {
            k: (rows, {"636": m[BASE], ALT: m[ALT]}) for k, (rows, m) in banks.items()
        }
        a = evaluar642.evaluate({"a": old}, 50)["decision"]
        b = run(banks)["decision"]
        for k in ("balance", "deltaU2IC95", "cambioErrorComun", "vetos"):
            self.assertEqual(a[k][ALT], b[k][ALT])
        self.assertEqual(b["lector"], ALT)
        self.assertEqual(b["deltaCifrasGeneral"][ALT], 36)
        self.assertEqual(b["deltaAciertosGeneral"][ALT], 36)
        self.assertEqual(b["balanceGeneral"][BASE], 50)
        self.assertEqual(b["balanceGeneral"][ALT], 100)
        self.assertEqual(evaluar642.BASE, "636")

    def test_paired_interval_and_totals_with_six_cells(self):
        a, b = fixture(), fixture(100)
        for banks in (a, b):
            banks["base"][1][ALT][::32] = 7.5
            banks["tono"][1][BASE][::32] = 7.5
        d = evaluate({"a": a, "b": b}, 50)["decision"]
        self.assertEqual(d["deltaU2GeneralIC95"][ALT], [0.0] * 3)
        self.assertEqual(d["deltaAciertosGeneral"][ALT], 0)
        self.assertEqual(d["lector"], BASE)
        for banks in (a, b):
            banks["tono"][1][BASE][:] = np.nan
            banks["base"][1][ALT][::16] = 7.5
        d = evaluate({"a": a, "b": b}, 50)["decision"]
        self.assertEqual(d["deltaAciertosGeneral"][ALT], 48)
        self.assertEqual(d["deltaCifrasGeneral"][ALT], 48)
        self.assertAlmostEqual(d["balanceGeneral"][ALT], 100 / 3)
        self.assertEqual(d["lector"], ALT)

    def test_general_error_veto_cannot_be_diluted_by_other_families(self):
        a, b = fixture(), winning(100)
        for _, m in a.values():
            m[BASE][[0, 8, 24]] = 7.5
            m[ALT][::8] = 7.5
        a["tono"][1][ALT][0] = 7.505
        self.assertEqual(evaluate({"a": a, "b": b}, 30)["decision"]["lector"], ALT)
        a["tono"][1][ALT][0] = 7.506
        d = evaluate({"a": a, "b": b}, 30)["decision"]
        self.assertEqual(d["lector"], BASE)
        self.assertEqual(d["vetos"][ALT], [
            {"replica": "a", "condicion": "tono", "motivos": ["maeComunGeneral"]}
        ])

    def test_each_general_requirement_is_binding(self):
        for reason in ("cifrasGeneral", "aciertosGeneral", "u2General"):
            with self.subTest(reason=reason):
                banks = fixture()
                for _, m in banks.values():
                    m[BASE][0] = m[ALT][0] = 7.5
                    m[ALT][8::16] = 7.5
                    if reason == "cifrasGeneral":
                        m[BASE][[16, 32]] = 8
                        m[ALT][48] = 7.5
                    if reason == "aciertosGeneral":
                        m[BASE][1] = 7.6
                    if reason == "u2General":
                        m[ALT][16], m[ALT][32] = 7.5, 8
                d = run(banks)["decision"]
                self.assertGreater(d["balance"][ALT], d["balance"][BASE])
                self.assertEqual(reasons(d), {reason})
                self.assertEqual(rank(d), [])
                self.assertEqual(d["lector"], BASE)

    def test_more_hits_on_same_measurements_and_paired_transitions(self):
        banks = fixture()
        for _, m in banks.values():
            m[BASE][[0, 16, 32, 48]] = [7.5, 8, 8, 7.5]
            m[ALT][[0, 16, 32, 64]] = [8, 7.5, 7.5, 7.5]
        report = run(banks)
        d = report["decision"]
        self.assertEqual(d["deltaCifrasGeneral"][ALT], 0)
        self.assertEqual(d["deltaAciertosGeneral"][ALT], 3)
        self.assertEqual(d["lector"], ALT)
        segment = prepare(report)["views"]["a"]["general"]["base"][ALT]["tramos"]["todas"]
        self.assertEqual((segment["ganadas"], segment["perdidas"]), (1, 1))
        self.assertEqual((segment["nuevosAciertos"], segment["aciertosPerdidos"]), (3, 2))
        self.assertAlmostEqual(segment["maeComun641S"], 1 / 3)

    def test_no_netting_of_alarms(self):
        for idx, flag in ((1, "fpNuevo"), (7, "anticipaNueva")):
            banks = winning()
            m = banks["deriva"][1]
            m[BASE][[idx, idx + 8]] = 7.2
            m[ALT][idx + 16] = 7.2
            d = run(banks)["decision"]
            self.assertEqual(reasons(d), {flag})
            self.assertEqual(d["lector"], BASE)

    def test_order_and_swift_veto(self):
        banks = winning()
        for _, m in banks.values():
            m["636"] = m[ALT].copy()
            m["636"][8::16] = np.nan
        d = run(banks)["decision"]
        self.assertEqual(rank(d), [ALT, "636"])
        d["vetos"][ALT].append(
            {"replica": "swift649", "condicion": "swift", "motivos": ["fpNuevo"]}
        )
        d["elegibles"][ALT] = False
        self.assertEqual(rank(d), ["636"])

    def test_integrity(self):
        banks = fixture()
        del banks["base"][1][BASE]
        with self.assertRaises(ValueError):
            run(banks)
        banks = fixture()
        for row in banks["base"][0]:
            row["origen"] = "copias"
        with self.assertRaises(ValueError):
            run(banks)
        banks = winning()
        with self.assertRaises(ValueError):
            evaluate({"a": banks, "b": banks}, 20)


class PanelTests(unittest.TestCase):
    def test_reference_columns_and_escaped_payload(self):
        banks = winning()
        injected = "Prueba <b> </script>"
        for _, m in banks.values():
            m[injected] = m[ALT].copy()
            m[injected][1] = 7.9
        report = run(banks)
        report["swift"] = report["replicas"]["a"]["base"]["modelos"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            save({"a": banks}, report, root)
            self.assertEqual(json.loads((root / "Resultados649.json").read_bytes()), report)
            self.assertEqual(json.loads((root / "Decision649.json").read_bytes()), report["decision"])
            with (root / "Cambios649.csv").open() as f:
                changes = list(csv.DictReader(f))
            self.assertEqual(len(changes), 3)
            self.assertEqual(changes[0][BASE], "")
            self.assertEqual(changes[0]["candidato"], "7.9")
            self.assertEqual(changes[0]["lector"], injected)
            with (root / "Resumen649.csv").open() as f:
                headers = next(csv.reader(f))
                for k in ("maeComun641S", "sesgoComun641S", "nuevosAciertos", "aciertosPerdidos"):
                    self.assertIn(k, headers)
            page = render(root)
            self.assertEqual(page.name, "Capilar649.html")
            raw = page.read_text().split('id="report">')[1].split("</script>")[0]
            self.assertNotIn(injected, raw)
            self.assertEqual(json.loads(raw)["swift"], report["swift"])
            with self.assertRaises(ValueError):
                render(root, root / "Resultados649.json")

    def test_adoption_confirmation_and_return_to_base(self):
        a, b = winning(), winning(100)
        report = run(a)
        second = evaluate({"b": b}, 30)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            save({"a": a}, report, root)
            for winner in (ALT, BASE, "desconocido"):
                second["adopcion"] = {"lector": winner}
                save({"b": b}, second, root, cycle=650)
                if winner == "desconocido":
                    with self.assertRaises(ValueError):
                        render(root)
                else:
                    self.assertEqual(read_stages(root)["adopted"]["lector"], winner)
                    self.assertEqual(render(root).name, "Capilar650.html")

    def test_descriptive_check_is_not_adoption(self):
        a, b = fixture(), winning(100)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            save({"a": a}, run(a), root)
            save({"b": b}, evaluate({"b": b}, 30), root, 650)
            data = read_stages(root)
            self.assertIsNone(data["adopted"])
            self.assertEqual(data["orden"], [])
            self.assertEqual(data["confirmation"]["orden"], [ALT])
            self.assertEqual(render(root, root / "personal.html").name, "personal.html")

    def test_invalid_aggregate(self):
        report = run(winning())
        report["decision"]["deltaCifrasGeneral"][ALT] += 1
        with self.assertRaises(ValueError):
            prepare(report)


if __name__ == "__main__":
    unittest.main()
