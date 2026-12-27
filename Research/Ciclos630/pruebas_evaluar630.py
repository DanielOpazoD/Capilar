"""Regresiones con señales ficticias. No se abren los bancos de confirmación."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from evaluar630 import CONDITIONS, evaluate, save


def example(n=24, start=10):
    rows = []
    for g in range(start, start + n):
        labels = (
            "llega",
            "sombra",
            "reflejo",
            "detenida",
            "giro",
            "mixta",
            "extendida",
            "pendiente",
        )
        for i, label in enumerate(labels):
            rows.append(
                {
                    "id": f"{g}.{i}",
                    "grupo": g,
                    "verdad": 7.5 if not i else None,
                    "caso": label,
                    "tardio": 8.2 if i == 7 else None,
                    "origen": ("general", "otrasLuces")[g % 2],
                }
            )
    return {
        c: (
            [r.copy() for r in rows],
            {m: np.full(len(rows), np.nan) for m in ("629", "nuevo")},
        )
        for c in CONDITIONS
    }


def run(banks):
    return evaluate({"ciclo": banks}, repetitions=60)


class PairedTests(unittest.TestCase):
    def test_improvement_without_common(self):
        banks = example()
        for _, m in banks.values():
            m["nuevo"][::8] = 7.75
        report = run(banks)
        choice = report["decision"]
        self.assertEqual(choice["lector"], "nuevo")
        self.assertIsNone(choice["cambioErrorComun"]["nuevo"])
        self.assertEqual(choice["deltaU2IC95"]["nuevo"], [100.0] * 3)
        a = report["replicas"]["ciclo"]["base"]
        self.assertEqual(a["modelos"]["nuevo"]["tramos"]["limite"]["estricto"], 24)
        self.assertEqual(a["modelos"]["nuevo"]["tramos"]["lentas"]["cifras"], 24)
        self.assertEqual(a["origen"]["general"]["nuevo"]["aciertosGanados"], 12)
        self.assertEqual(a["diferencias"]["nuevo"]["aciertos_lentas"], [100] * 3)
        self.assertNotIn("maeComun", a["diferencias"]["nuevo"])
        banks["deriva"][1]["nuevo"][::8] = 8
        decision = run(banks)["decision"]
        self.assertEqual(decision["lector"], "629")
        self.assertGreater(decision["balance"]["nuevo"], decision["balance"]["629"])
        self.assertEqual(decision["vetos"]["nuevo"][0]["motivos"], ["sinComunes"])

    def test_same_count_different_false_identity(self):
        for index, flag in ((1, "fpNuevo"), (7, "anticipaNueva")):
            banks = example()
            for _, m in banks.values():
                m["nuevo"][::8] = 7.5
            m = banks["tono"][1]
            m["629"][index], m["nuevo"][index + 8] = 7.8, 7.8
            info = run(banks)
            result = info["replicas"]["ciclo"]["tono"]["modelos"]["nuevo"]
            self.assertEqual(result[flag], 1)
            self.assertEqual(result["fpEvitado"] + result["anticipaEvitada"], 1)
            self.assertFalse(info["decision"]["elegibles"]["nuevo"])
            self.assertEqual(info["decision"]["lector"], "629")
            with tempfile.TemporaryDirectory() as name:
                p = Path(name)
                save({"ciclo": banks}, info, p)
                saved = json.loads((p / "Resultados630.json").read_bytes())
                self.assertEqual(saved, info)
                with (p / "Cambios630.csv").open() as f:
                    changes = list(csv.DictReader(f))
                self.assertEqual(
                    [x["id"] for x in changes], [f"10.{index}", f"11.{index}"]
                )
                self.assertEqual(changes[1]["cambio"], flag)
                self.assertTrue(all(x["condicion"] == "tono" for x in changes))
                with (p / "Resumen630.csv").open() as f:
                    summary = list(csv.DictReader(f))
                self.assertEqual(len(summary), 3 * 3 * 2 * 5)
                partial = [x["u2"] for x in summary if x["tramo"] != "todas"]
                self.assertFalse(any(partial))

    def test_no_worsening_common_error_or_disjoint_support(self):
        banks = example()
        for _, m in banks.values():
            m["629"][0] = 7.5
            m["nuevo"][::8] = 7.505
        self.assertEqual(run(banks)["decision"]["lector"], "nuevo")
        banks["base"][1]["nuevo"][0] = 7.506
        self.assertEqual(run(banks)["decision"]["lector"], "629")
        banks["base"][1]["nuevo"][0] = np.nan
        self.assertFalse(run(banks)["decision"]["elegibles"]["nuevo"])

    def test_paired_optics_cancel(self):
        banks = example()
        # Ganancia y pérdida en las mismas familias. La distribución del
        # promedio es degenerada únicamente si las cámaras se remuestrean juntas.
        banks["base"][1]["nuevo"][::24] = 7.6
        banks["tono"][1]["629"][::24] = 7.6
        info = run(banks)["decision"]
        self.assertEqual(info["deltaU2IC95"]["nuevo"], [0] * 3)
        self.assertEqual(info["lector"], "629")

    def test_replicas_are_independent_and_equally_weighted(self):
        a, b = example(), example(48, start=100)
        for _, models in a.values():
            models["nuevo"][::8] = 7.5
        report = evaluate({"A": a, "B": b}, repetitions=50)
        self.assertEqual(report["decision"]["deltaU2IC95"]["nuevo"], [50] * 3)
        with self.assertRaises(ValueError):
            evaluate({"A": a, "B": a}, repetitions=10)

    def test_edges_and_strict_error(self):
        banks = example(4)
        for rows, models in banks.values():
            for i, truth in enumerate((2.8, 3.0, 6.0, 8.0)):
                rows[i * 8]["verdad"] = truth
                models["nuevo"][i * 8] = truth - 0.5
        report = run(banks)
        segments = report["replicas"]["ciclo"]["base"]["modelos"]["nuevo"]["tramos"]
        self.assertEqual(segments["rapidas"]["n"], 1)
        self.assertEqual(segments["medias"]["n"], 1)
        self.assertEqual(segments["lentas"]["n"], 2)
        self.assertEqual(segments["limite"]["n"], 1)
        self.assertEqual(segments["todas"]["estricto"], 0)
        self.assertEqual(segments["todas"]["flexible"], 2)
        self.assertFalse(report["decision"]["deltaU2IC95"])

    def test_malformed_inputs(self):
        for bad in (
            "orden",
            "verdad",
            "lector",
            "serie",
            "id",
            "pendiente",
            "copia",
            "infinito",
            "fallo",
        ):
            with self.subTest(bad=bad):
                banks = example()
                rows, models = banks["base"]
                if bad == "orden":
                    rows.reverse()
                elif bad == "verdad":
                    rows[0]["verdad"] -= 0.01
                elif bad == "lector":
                    del models["nuevo"]
                elif bad == "serie":
                    del banks["tono"]
                elif bad == "id":
                    rows[1]["id"] = rows[0]["id"]
                elif bad == "pendiente":
                    rows[7]["caso"] = "sombra"
                elif bad == "copia":
                    rows[3]["caso"] = "copia"
                    models["nuevo"][3] = 1
                elif bad == "infinito":
                    models["nuevo"][2] = np.inf
                elif bad == "fallo":
                    rows[0]["fallo"] = "incompleto"
                    models["nuevo"][0] = 7.5
                with self.assertRaises(ValueError):
                    run(banks)


if __name__ == "__main__":
    unittest.main()
