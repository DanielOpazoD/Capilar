"""Comprobar por separado las puertas de admisión, el reloj y las dos rutas de exportación."""

import csv
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from pruebas_selector607 import CAMERA

import decision636
import lector636
from pruebas633 import prepared


class Consenso(unittest.TestCase):
    def test_puertas(self):
        flags = np.array(list(itertools.product([False, True], repeat=5)))
        keys = ["629", "630S", "633R", "633C", "632T"]
        supplied = {
            k: np.where(flag, i + 1, np.nan)
            for i, (k, flag) in enumerate(zip(keys, flags.T, strict=True))
        }
        out = decision636.consensus(supplied)
        for i, (old, prior, strict, spectral, clock) in enumerate(flags):
            with self.subTest(row=i):
                timed = old and clock and (prior or strict)
                new = not old and spectral and (prior or strict)
                self.assertEqual(np.isfinite(out["636T"][i]), timed)
                self.assertEqual(np.isfinite(out["636"][i]), timed or new)
                if new:
                    self.assertEqual(out["636"][i], 4)
                if timed:
                    self.assertEqual(out["636"][i], 5)

    def test_invalida(self):
        a, f, g = prepared()
        for mode in ("636", "636T"):
            self.assertTrue(
                np.isnan(decision636.read(a, f, dict(g, ok=~g["ok"]), mode)).all()
            )
        with self.assertRaises(ValueError):
            decision636.read(a, f, g, "otro")

    def test_entrada(self):
        z = np.zeros((121, 21, 3))
        q = np.ones((121, 21))
        pos = np.zeros((121, 2))
        z[20, 2, 1] = np.nan
        self.assertIsNone(lector636.predict(z, q, pos)[0])
        with self.assertRaises(ValueError):
            lector636.analyze({}, 0, "633B")

    def test_cli_archivada(self):
        with tempfile.TemporaryDirectory() as d:
            comp = Path(d) / "componentes.csv"
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    lector636.__file__,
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
            info = json.loads(proc.stdout)
            self.assertEqual(info["lector"], lector636.CURRENT)
            self.assertEqual(info["muestrasComponentes"], 101)
            self.assertTrue(info["origenComponentes"].startswith("Redes 631."))
            self.assertEqual(len(comp.read_text().splitlines()), 102)

    def test_salidas(self):
        doc = json.loads(CAMERA.read_bytes())
        with tempfile.TemporaryDirectory() as d:
            zone = Path(d) / "zonas.csv"
            comp = Path(d) / "partes.csv"
            for mode in ("636", "636T", "629"):
                ans = lector636.analyze(doc, 4000000, mode)
                self.assertEqual(ans["lector"], mode)
                self.assertAlmostEqual(
                    ans["T90_s"], 7.56644 if mode == "629" else 7.55295, delta=0.001
                )
            ans = lector636.analyze(doc, 4000000, "636", zone, comp)
            self.assertTrue(ans["origenComponentes"].startswith("Redes 631."))
            self.assertFalse(ans["relojes"]["nuevaMedicion"])
            self.assertEqual(ans["contrastesExportados"], 1313)
            self.assertEqual(len(zone.read_text().splitlines()), 1314)
            with comp.open() as f:
                _, *data = csv.reader(f)
            time, raw, tissue, light, camera, error = np.array(data, float).T
            np.testing.assert_allclose(time, np.arange(101) / 10)
            np.testing.assert_allclose(raw, tissue + light + camera + error, atol=1e-6)
            with self.assertRaises(FileExistsError):
                lector636.analyze(doc, 4000000, components=comp)


if __name__ == "__main__":
    unittest.main()
