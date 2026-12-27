"""Pruebas de confirmación, del par óptico y del lector individual."""

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import lector643
import numpy as np
from caso643 import paired
from confirmar643 import preferred, replicate
from pruebas_selector607 import CAMERA


def fixture(scores, selected, blocked=()):
    return {
        "balance": scores,
        "elegibles": {m: m not in blocked for m in scores},
        "cambioErrorComun": dict.fromkeys(scores, 0.0),
        "lector": selected,
    }


class Confirmation(unittest.TestCase):
    def setUp(self):
        self.initial = fixture({"636": 0, "A": 2, "B": 1, "C": 3}, "A", ("C",))
        self.other = fixture({"636": 0, "A": 1, "B": 2}, "B")

    def test_fixed_order(self):
        self.assertEqual(preferred(self.initial), ["A", "B"])
        self.assertEqual(replicate(self.initial, self.other)["lector"], "A")

    def test_veto(self):
        self.other["elegibles"]["A"] = False
        self.assertEqual(replicate(self.initial, self.other)["lector"], "B")
        self.other["balance"]["B"] = 0
        self.assertEqual(replicate(self.initial, self.other)["lector"], "636")

    def test_frozen(self):
        with self.assertRaises(ValueError):
            replicate(self.initial, self.initial)
        self.initial["lector"] = "B"
        with self.assertRaises(ValueError):
            replicate(self.initial, self.other)

    def test_case(self):
        pair = paired(10002011)
        a, b = pair["llega"], pair["mixta"]
        self.assertAlmostEqual(a["T90"], 6.00947, places=4)
        self.assertIsNone(b["T90"])
        self.assertLess(max(b["fase"]), 0.9)
        self.assertGreater(max(a["fase"]), 0.9)
        self.assertGreater(abs(b["fijo"][-1] - a["fijo"][-1]), 0.1)
        self.assertLess(abs(b["camara"][-1] - a["camara"][-1]), 0.015)


class Reader(unittest.TestCase):
    def test_selector_archivado(self):
        d = Path(__file__).resolve().parent
        selected = json.loads((d / "Adopcion643.json").read_text())
        self.assertEqual(selected["lector"], lector643.CURRENT)
        with tempfile.TemporaryDirectory() as dest:
            comp = Path(dest) / "componentes.csv"
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    lector643.__file__,
                    str(CAMERA),
                    "--retirada-us",
                    "4000000",
                    "--guardar-componentes",
                    str(comp),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            response = json.loads(proc.stdout)
            self.assertEqual(response["lector"], selected["lector"])
            self.assertTrue(response["origenComponentes"].startswith("Redes 638."))
            self.assertEqual(response["muestrasComponentes"], 101)
            self.assertEqual(len(comp.read_text().splitlines()), 102)
            self.assertIsNone(response["evaluacionTemporal"])

    def test_versions(self):
        doc = json.loads(CAMERA.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            comp = Path(tmp) / "componentes.csv"
            zones = Path(tmp) / "zonas.csv"
            before = lector643.analyze(doc, 4000000, "636")
            after = lector643.analyze(doc, 4000000, csv_file=zones, components=comp)
            self.assertAlmostEqual(before["T90_s"], 7.55295, delta=0.001)
            self.assertAlmostEqual(after["T90_s"], 7.55961, delta=0.001)
            self.assertEqual(after["lector"], lector643.CURRENT)
            self.assertTrue(after["origenComponentes"].startswith("Redes 638."))
            self.assertEqual(after["relojes"]["decision636"], "con cifra")
            self.assertFalse(after["relojes"]["nuevaMedicion"])
            self.assertEqual(len(zones.read_text().splitlines()), 1314)
            with comp.open() as handle:
                _, *values = csv.reader(handle)
            seconds, raw, tissue, ambient, camera, error = np.array(values, float).T
            np.testing.assert_allclose(seconds, np.arange(101) / 10)
            np.testing.assert_allclose(
                raw - tissue - ambient - camera, error, atol=2e-6
            )
            with self.assertRaises(FileExistsError):
                lector643.analyze(doc, 4000000, components=comp)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            lector643.analyze({}, 4000000, "641G")
        z = np.zeros((121, 21, 3))
        z[50, 8, 0] = np.nan
        self.assertIsNone(
            lector643.predict(z, np.ones((121, 21)), np.zeros((121, 2)))[0]
        )


if __name__ == "__main__":
    unittest.main()
