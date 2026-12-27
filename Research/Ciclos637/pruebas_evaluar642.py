"""Datos ficticios únicamente. Activar entorno.sh y ejecutar python3 -B -m unittest pruebas_evaluar642."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

import evaluar630
import visor635
from evaluar642 import BASE, CONDITIONS, evaluate, save
from pruebas_evaluar630 import example
from visor642 import WORK, prepare, render

TESTS = WORK / "visor"
ALT = "Seguimiento local"


def sample(n=24, start=10):
    banks = example(n, start)
    for rows, models in banks.values():
        models[BASE] = models.pop("629")
        models[ALT] = models.pop("nuevo")
    return banks


def run(banks):
    return evaluate({"prueba": banks}, repetitions=50)


class ReferenceTests(unittest.TestCase):
    def test_reference_can_coexist_with_629(self):
        banks = sample()
        for _, models in banks.values():
            models["629"] = models[BASE].copy()
            models[BASE][0] = 7.6
            models[ALT][::8] = 7.55
        report = evaluate({"629": banks}, 60)
        choice = report["decision"]
        self.assertEqual(choice["lector"], ALT)
        self.assertEqual(choice["balance"]["629"], 0)
        self.assertGreater(choice["balance"][BASE], 0)
        self.assertNotIn(BASE, report["replicas"]["629"]["base"]["diferencias"])
        for groups in [report["replicas"]["629"]["base"]["modelos"],
                       prepare(report)["views"]["629"]["general"]["base"]]:
            t = groups[ALT]["tramos"]["limite"]
            self.assertAlmostEqual(t["maeComun636"], 0.1)
            self.assertAlmostEqual(t["maeComun"], 0.05)
            self.assertNotIn("maeComun629", t)
        self.assertEqual(evaluar630.BASE, "629")
        self.assertEqual(visor635.BASE, "629")
        self.assertEqual(evaluar630.CONDITIONS, CONDITIONS)

    def test_fewer_alarms_still_vetoed_if_one_is_new(self):
        for index, flag in ((1, "fpNuevo"), (7, "anticipaNueva")):
            with self.subTest(flag=flag):
                banks = sample()
                for _, models in banks.values():
                    models[ALT][::8] = 7.5
                m = banks["tono"][1]
                m[BASE][[index, index + 8]] = 7.9
                m[ALT][index + 16] = 7.9
                report = run(banks)
                d = report["decision"]
                self.assertGreater(d["balance"][ALT], d["balance"][BASE])
                self.assertEqual(d["lector"], BASE)
                self.assertEqual(d["vetos"][ALT], [
                    {"replica": "prueba", "condicion": "tono", "motivos": [flag]}
                ])
                result = prepare(report)["views"]["prueba"]["total"]["tono"][ALT]
                self.assertEqual(result[flag], 1)
                self.assertEqual(result["fpEvitado"] + result["anticipaEvitada"], 2)

    def test_veto_for_timing(self):
        banks = sample()
        for _, m in banks.values():
            m[BASE][0] = 7.5
            m[ALT][::8] = 7.505
        self.assertEqual(run(banks)["decision"]["lector"], ALT)
        m = banks["deriva"][1]
        m[ALT][0] = 7.506
        self.assertEqual(run(banks)["decision"]["vetos"][ALT][0]["motivos"], ["maeComun"])
        m[ALT][0] = np.nan
        self.assertEqual(run(banks)["decision"]["lector"], BASE)
        m[BASE][0] = np.nan
        self.assertEqual(run(banks)["decision"]["lector"], ALT)
        m[ALT][::8] = 8
        self.assertEqual(run(banks)["decision"]["vetos"][ALT][0]["motivos"], ["sinComunes"])

    def test_joint_bootstrap_and_ranking(self):
        a, b = sample(), sample(48, start=100)
        for banks in (a, b):
            banks["base"][1][ALT][::24] = 7.5
            banks["tono"][1][BASE][::24] = 7.5
        report = evaluate({"a": a, "b": b}, 100)
        self.assertEqual(report["decision"]["deltaU2IC95"][ALT], [0.0] * 3)
        self.assertEqual(report["decision"]["lector"], BASE)
        for banks in (a, b):
            for _, m in banks.values():
                m["Alternativa"] = m[BASE].copy()
                if banks is a:
                    m["Alternativa"][::8] = 7.5
                m["Segundo"] = m[BASE].copy()
                if banks is a:
                    m["Segundo"][::16] = 7.5
        decision = evaluate({"a": a, "b": b}, 100)["decision"]
        self.assertEqual(decision["lector"], "Alternativa")
        self.assertAlmostEqual(decision["balance"]["Alternativa"] - decision["balance"][BASE],
                               (1 - 1 / 9) * 50)

    def test_general_limit_and_weighted_mae(self):
        a, b = sample(), sample(48, start=100)
        for banks, pred in ((a, 7.5), (b, 7.75)):
            for rows, m in banks.values():
                for i, truth in enumerate((7.49, 7.5, 8.0)):
                    rows[i * 16]["verdad"] = truth
                m[BASE][::8] = 7.5
                m[ALT][::8] = pred
        report = evaluate({"a": a, "b": b}, repetitions=30)
        original = json.dumps(report)
        views = prepare(report)["views"]
        self.assertEqual(json.dumps(report), original)
        combined = views["total"]["general"]["base"][ALT]["tramos"]["limite"]
        self.assertEqual(combined["n"], 34)
        self.assertEqual(combined["estricto"], 33)
        self.assertAlmostEqual(combined["mae"], (0.5 + 23 * 0.25) / 34)
        self.assertAlmostEqual(combined["maeComun636"], 1.0 / 34)

    def test_bad_data(self):
        for bad in ("referencia", "filas", "nombre", "compartida"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                banks = sample()
                if bad == "referencia":
                    del banks["base"][1][BASE]
                if bad == "filas":
                    banks["tono"][0].reverse()
                if bad == "nombre":
                    for _, m in banks.values():
                        m["  "] = m.pop(ALT)
                if bad == "compartida":
                    evaluate({"a": banks, "b": banks}, repetitions=10)
                else:
                    run(banks)


class OutputTests(unittest.TestCase):
    def test_json_csv_and_local_panel(self):
        banks = sample()
        name = "Candidato A </script> & B"
        for _, m in banks.values():
            m[BASE][1] = 7.9
            m[ALT][9] = 7.6
            m[name] = m[BASE].copy()
            m[name][::8] = 7.5
        report = run(banks)
        TESTS.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=TESTS) as tmp:
            folder = Path(tmp)
            save({"prueba": banks}, report, folder)
            self.assertEqual(json.loads((folder / "Resultados642.json").read_bytes()), report)
            self.assertEqual(json.loads((folder / "Decision642.json").read_bytes())["lector"], name)
            with (folder / "Cambios642.csv").open() as f:
                changes = list(csv.DictReader(f))
            self.assertEqual(len(changes), 6)
            self.assertEqual(changes[0]["636"], "7.9")
            self.assertEqual(changes[1]["candidato"], "7.6")
            self.assertEqual(changes[1]["cambio"], "fpNuevo")
            with (folder / "Predicciones642.csv").open() as f:
                self.assertEqual(next(csv.reader(f))[-3:], [BASE, ALT, name])
            with (folder / "Resumen642.csv").open() as f:
                headers = next(csv.reader(f))
                self.assertIn("maeComun636", headers)
                self.assertIn("sesgoComun636", headers)
                self.assertNotIn("maeComun629", headers)
            page = render(folder)
            self.assertEqual(page.name, "Capilar642.html")
            html = page.read_text()
            raw = html.split('id="report">')[1].split("</script>")[0]
            self.assertNotIn(name, raw)
            self.assertEqual(json.loads(raw), prepare(report))
            self.assertEqual(render(folder, folder / "otro.html").read_text(), html)
            with self.assertRaises(ValueError):
                render(folder, folder / "Resultados642.json")

    def test_invalid_report(self):
        report = run(sample())
        report["replicas"]["prueba"]["base"]["modelos"][ALT]["fpNuevo"] = 1
        with self.assertRaises(ValueError):
            prepare(report)


if __name__ == "__main__":
    unittest.main()
