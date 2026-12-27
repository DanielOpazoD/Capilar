"""Revisión del protocolo y de la aritmética que sustenta la decisión 659."""

import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from confirmar659 import replicate
from sintesis659 import main

HERE = Path(__file__).parent


def load(file):
    return json.loads((HERE / file).read_bytes())


class Review(unittest.TestCase):
    def test_promotion(self):
        first, last = (load(f"Decision{i}.json") for i in (658, 659))
        replay = replicate(first, last)
        resolved = load("Adopcion659.json")
        self.assertEqual(replay, {k: v for k, v in resolved.items() if k != "actual"})
        winner = resolved["lector"]
        self.assertEqual(winner, resolved["actual"])
        for stage, decision in [(658, first), (659, last)]:
            self.assertFalse(decision["vetos"][winner])
            self.assertGreater(decision["deltaAciertosGeneral"][winner], 0)
            self.assertGreater(decision["deltaCifrasGeneral"][winner], 0)
            report = load(f"Comprobacion{stage}.json")
            self.assertTrue(report["igualSeleccionYVetos"])
            self.assertTrue(report["igualOrden"])
            self.assertTrue(report["igualesMotivos"])
            for key, bank in report["series"].items():
                events = [v for v in load("Transiciones659.json") if v["serie"] == key]
                for event in events:
                    self.assertEqual(event["caso"], "llega")

                    def missing(k, v=event):
                        return [v[d][k] is None for d in ("lote", "individual")]

                    self.assertEqual(missing(winner), missing("648S"))
                for model in ("648S", winner):
                    changes = 0
                    flips = 0
                    for event in events:
                        a, b = event["lote"][model], event["individual"][model]
                        changes += int((a is None) != (b is None))
                        hits = [
                            v is not None and abs(v - event["T90"]) < 0.5
                            for v in [a, b]
                        ]
                        flips += int(hits[0] != hits[1])
                    self.assertEqual(
                        bank["lectores"][model]["cambiosAdmision"], changes
                    )
                    self.assertEqual(bank["lectores"][model]["cambiosAcierto"], flips)
        swift = load("MetricasSwift658.json")[winner]
        self.assertEqual(swift["fpNuevo"] + swift["anticipaNueva"], 0)

    def test_identity(self):
        winner = load("Adopcion659.json")["actual"]
        for stage in (658, 659):
            with (HERE / f"Cambios{stage}.csv").open() as file:
                for row in csv.DictReader(file):
                    if row["lector"] == winner:
                        self.assertNotIn(row["cambio"], ["fpNuevo", "anticipaNueva"])

    def test_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for file in ("Balance659.csv", "Optica658.csv", "Optica659.csv"):
                shutil.copyfile(HERE / file, root / file)
            main(root)
            for file in ("Totales659.csv", "Color659.csv"):
                self.assertEqual((root / file).read_bytes(), (HERE / file).read_bytes())
