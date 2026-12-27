"""Casos pequeños para la auditoría de CPU y el balance por familia."""

import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import balance659 as balance
import comprobar659 as cpu


class Individual(unittest.TestCase):
    def test_rotation_and_every_admission(self):
        values = np.full((513, 2), np.nan)
        values[10, 0] = 3
        values[94, 1] = 4
        mask = cpu.selection(values)
        self.assertTrue(mask[10] and mask[94])
        self.assertTrue(mask[::64].all())
        self.assertTrue(mask[np.arange(8) * 65].all())
        self.assertEqual(mask.sum(), 18)

    def test_admission_threshold_and_shift_are_separate(self):
        labels = [{"verdad": 3}, {"verdad": 5}, {"verdad": None}]
        a = np.array([[3.4999], [5.0], [2.0]])
        b = np.array([[3.5001], [5.2], [np.nan]])
        data = cpu.compare(labels, ["x"], a, b, cpu.selection(a))["lectores"]["x"]
        self.assertEqual(data["cambiosAdmision"], 1)
        self.assertEqual(data["cambiosAcierto"], 1)
        self.assertAlmostEqual(data["difMax"], 0.2)
        a[2] = np.nan
        b[2] = 1.0
        with self.assertRaises(ValueError):
            cpu.compare(labels, ["x"], a, b, cpu.selection(a))

    def test_reject_missing_selected_row(self):
        a = np.array([[np.nan, 2.0], [3.0, np.nan]])
        with self.assertRaises(AssertionError):
            cpu.compare([{}, {}], ["x", "y"], a, a, np.array([True, False]))


class Report(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.adopt("new")
        self.write_data(658, 100)
        self.write_data(659, 200)

    def adopt(self, chosen):
        (self.work / "Adopcion659.json").write_text(
            json.dumps({"lector": chosen, "actual": chosen})
        )

    def write_data(self, cycle, offset, alert=""):
        cases = [
            "llega",
            "detenida",
            "sombra",
            "reflejo",
            "extendida",
            "giro",
            "mixta",
            "pendiente",
        ]
        with (self.work / f"Predicciones{cycle}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(
                [
                    "condicion",
                    "origen",
                    "grupo",
                    "id",
                    "caso",
                    "T90",
                    balance.BASE,
                    "new",
                ]
            )
            for c in balance.CAMERAS:
                for index, source in enumerate(balance.SOURCES):
                    group = offset + index
                    for j, kind in enumerate(cases):
                        y = ""
                        old = ""
                        new = ""
                        if kind == "llega":
                            y = 7.8
                            old = ["", 7.3, 7.8][index]
                            new = [7.7, 7.8, ""][index]
                        elif kind == alert:
                            new = 3
                        w.writerow(
                            [c, source, group, f"{group}.{j}", kind, y, old, new]
                        )

    def test_family_denominator_is_not_camera_count(self):
        balance.write(self.work)
        stability = json.loads((self.work / "Estabilidad659.json").read_bytes())
        self.assertEqual(stability["conjunto"]["familias"], 6)
        self.assertEqual(stability["general"]["deNingunaACifra"], 2)
        with (self.work / "Balance659.csv").open() as file:
            row = next(
                r
                for r in csv.DictReader(file)
                if r["lector"] == "new"
                and r["ensayo"] == "conjunto"
                and r["origen"] == "total"
                and r["tramo"] == "total"
            )
        for key, value in {
            "llegadas": 6,
            "cifras": 4,
            "nuevas": 2,
            "aciertos_nuevas": 2,
            "retiradas": 2,
            "aciertos_retirados": 2,
            "comunes": 2,
            "a_acierto": 2,
            "controles": 36,
            "pendientes": 6,
        }.items():
            self.assertEqual(int(row[key]), value)

    def test_reference_retained(self):
        self.adopt(balance.BASE)
        balance.write(self.work)
        with (self.work / "Balance659.csv").open() as file:
            rows = list(csv.DictReader(file))
        self.assertEqual({r["lector"] for r in rows}, {balance.BASE})
        self.assertFalse(any(int(r["nuevas"]) for r in rows))

    def test_new_alarms_and_family_overlap_fail(self):
        for kind in ("pendiente", "sombra"):
            self.write_data(659, 200, alert=kind)
            with self.assertRaisesRegex(ValueError, "alarma"):
                balance.write(self.work)
        self.write_data(659, 100)
        with self.assertRaisesRegex(ValueError, "repitieron"):
            balance.write(self.work)
