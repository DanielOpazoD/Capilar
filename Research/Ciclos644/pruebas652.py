"""Comparar el selector con el lector aislado una vez cerrada la confirmación."""

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import lector652
import numpy as np
from ensayo649 import read_individual
from familias652 import BASE
from pruebas_selector607 import CAMERA


def call(*args):
    """La regresión histórica se ejecuta con el lector elegido en 652."""
    return subprocess.run(
        [sys.executable, "-B", lector652.__file__, *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


class Entry(unittest.TestCase):
    def test_actual(self):
        target = lector652.CURRENT
        with tempfile.TemporaryDirectory() as temp:
            curves = Path(temp) / "zonas.csv"
            comp = Path(temp) / "componentes.csv"
            p = call(
                CAMERA,
                "--retirada-us",
                4_000_000,
                "--guardar-componentes",
                comp,
                "--guardar-color",
                curves,
            )
            self.assertEqual(p.returncode, 0, p.stderr)
            v = json.loads(p.stdout)
            self.assertEqual(v["lector"], target)
            self.assertEqual(len(comp.read_text().splitlines()), 102)
            self.assertEqual(len(curves.read_text().splitlines()), 1314)
            if target != BASE:
                self.assertTrue(v["origenComponentes"].startswith("Redes 645."))
            with comp.open() as stream:
                _, *data = csv.reader(stream)
            seconds, raw, tissue, light, camera, error = np.asarray(data, float).T
            np.testing.assert_allclose(seconds, np.arange(101) / 10)
            np.testing.assert_allclose(raw - tissue - light - camera, error, atol=2e-6)
            with self.assertRaises(FileExistsError):
                lector652.analyze(
                    json.loads(CAMERA.read_bytes()), 4_000_000, csv_file=curves
                )

    def test_archived(self):
        doc = json.loads(CAMERA.read_bytes())
        old = lector652.analyze(doc, 4_000_000, "641S")
        self.assertAlmostEqual(old["T90_s"], 7.55961, places=4)
        z, q, pos, _ = lector652.lector627.signals(doc, 4_000_000)
        trial = read_individual(z, q, pos, stage=651)
        now = lector652.predict(z, q, pos)[0]
        self.assertAlmostEqual(now, trial[lector652.CURRENT], delta=1e-4)

    def test_controls(self):
        doc = json.loads(CAMERA.read_bytes())
        z, q, pos, _ = lector652.lector627.signals(doc, 4_000_000)
        with self.assertRaises(ValueError):
            lector652.predict(z, q, pos, "648A")
        z[21, 0, 0] = np.nan
        self.assertIsNone(lector652.predict(z, q, pos)[0])

    def test_observed(self):
        root = Path(__file__).parent
        for cycle in (649, 650, 651, 652):
            rpt = json.loads((root / f"Resultados{cycle}.json").read_text())
            self.assertIn(lector652.CURRENT, rpt["decision"]["elegibles"])
            self.assertTrue(rpt["decision"]["elegibles"][lector652.CURRENT])
            audit = json.loads((root / f"Comprobacion{cycle}.json").read_text())
            self.assertTrue(audit["igualSeleccionYVetos"])
            for entry in audit["series"].values():
                self.assertEqual(
                    entry["lectores"][lector652.CURRENT]["cambiosAdmision"], 0
                )


if __name__ == "__main__":
    unittest.main()
