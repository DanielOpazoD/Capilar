"""Pruebas del lector de una toma y de los límites de la promoción experimental."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from pruebas_selector607 import CAMERA, call

from calibrar611 import load
from decision611 import decide
from generar612 import BANKS, WORK
from lector612 import analyze
from reconstruir610 import HERE


class Reader(unittest.TestCase):
    def test_incomplete(self):
        for r in [4_000_000, None, -1]:
            self.assertIsNone(analyze({}, r)["T90_s"])
        with self.assertRaises(TypeError):
            analyze([], 4_000_000)
        self.assertIsNone(analyze(json.loads(CAMERA.read_bytes()), 12_000_000)["T90_s"])

    def test_no_training(self):
        for key in BANKS:
            with self.assertRaises(ValueError):
                load(key)

    def test_export(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "zonas.csv"
            proc = call(CAMERA, "--retirada-us", 4_000_000, "--guardar-color", p)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with p.open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 1313)
            self.assertEqual(len({(r["tiempo_s"], r["zona"]) for r in rows}), 1313)
            self.assertTrue(
                np.isfinite([[float(v) for v in row.values()] for row in rows]).all()
            )
            saved = p.read_bytes()
            with self.assertRaises(FileExistsError):
                analyze(json.loads(CAMERA.read_bytes()), 4_000_000, csv_file=p)
            self.assertEqual(p.read_bytes(), saved)
            self.assertEqual(json.loads(proc.stdout)["contrastesExportados"], 1313)

    def test_precommitted(self):
        results = json.loads((HERE / "Resultados612.json").read_text())["total"][
            "modelos"
        ]
        a, b = results["607"], results["612"]
        self.assertEqual(b["fpNuevo"] + b["anticipaNueva"], 0)
        self.assertLess(b["maeComun"], b["maeComun607"])
        self.assertLess(b["fp"], a["fp"])
        for metric in ("estricto", "cifras"):
            self.assertGreater(
                b["tramos"]["todas"][metric], a["tramos"]["todas"][metric]
            )

    @unittest.skipUnless(
        (WORK / "swift612_612.npy").exists(), "Se requiere el ensayo Swift"
    )
    def test_single(self):
        rows = json.loads((WORK / "swift612.json").read_text())
        b = np.load(WORK / "swift612_607.npz")["d"]
        d = np.load(WORK / "swift612_612.npy")
        for m in [
            np.isfinite(d),
            np.isnan(d),
            np.isfinite(b) & ~np.isfinite(d),
            [bool(r.get("fallo")) for r in rows],
        ]:
            for i in np.flatnonzero(m)[:4]:
                doc = json.loads(
                    (WORK / "swift612/camara600" / rows[i]["id"]).read_bytes()
                )
                value = analyze(doc, 4_000_000, "612")["T90_s"]
                if np.isfinite(d[i]):
                    self.assertAlmostEqual(value, d[i], delta=0.002)
                else:
                    self.assertIsNone(value)

    @unittest.skipUnless(
        (WORK / "principal612_612.npy").exists(),
        "Se requieren resultados de la réplica",
    )
    def test_no_unsupported(self):
        for key in BANKS:
            with np.load(WORK / (key + "_indicadores.npz")) as v:
                f = dict(v)
            with np.load(WORK / (key + "_607.npz")) as v:
                t, s, valid, b = [v[k] for k in ("t", "score", "valid", "d")]
            for mode in ("612", "611B", "611T", "611S"):
                d = decide(t, s, valid, f, mode)
                np.testing.assert_allclose(
                    d, np.load(WORK / f"{key}_{mode}.npy"), equal_nan=True
                )
                self.assertFalse(np.isfinite(d[~valid]).any())
                if mode in ("611S", "611T"):
                    self.assertFalse(np.isfinite(d[~np.isfinite(b)]).any())
            with self.assertRaises(ValueError):
                decide(t, s, valid, f, "xxx")


if __name__ == "__main__":
    unittest.main()
