"""Contrato de lector individual y aplicación del protocolo congelado."""

import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch
from pruebas_selector607 import CAMERA, DUAL, call

import lector665
from confirmar665 import replicate
from sintesis665 import main

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_bytes())


class Review(unittest.TestCase):
    def test_adoption(self):
        d, e = [load(f"Decision{i}.json") for i in (664, 665)]
        adoption = load("Adopcion665.json")
        self.assertEqual(
            replicate(d, e), {k: v for k, v in adoption.items() if k != "actual"}
        )
        model = adoption["actual"]
        self.assertEqual(model, adoption["lector"])
        self.assertEqual(model, lector665.CURRENT)
        for stage, decision in ((664, d), (665, e)):
            self.assertFalse(decision["vetos"][model])
            if model != "657P":
                self.assertGreater(decision["deltaAciertosGeneral"][model], 0)
                self.assertGreaterEqual(decision["deltaCifrasGeneral"][model], 0)
                for key in ("balance", "balanceGeneral"):
                    self.assertGreater(decision[key][model], decision[key]["657P"])
            cpu = load(f"Comprobacion{stage}.json")
            self.assertTrue(cpu["igualSeleccionYVetos"])
            self.assertFalse(cpu["decisionCPU"]["vetos"][model])
            with (HERE / f"Causas{stage}.csv").open() as source:
                rows = [
                    r
                    for r in csv.DictReader(source)
                    if r["lector"] == model
                    and r["replica"] == "total"
                    and r["camara"] == "juntas"
                    and r["origen"] == "total"
                ]
            self.assertTrue(rows)
            self.assertFalse(any(int(r["nuevas"]) for r in rows))
        swift = load("MetricasSwift664.json")[model]
        self.assertEqual(swift["fpNuevo"] + swift["anticipaNueva"], 0)

    def test_residual(self):
        with (HERE / "Residuo665.csv").open() as f:
            events = list(csv.DictReader(f))
        self.assertEqual(len(events), len({(r["serie"], r["id"]) for r in events}))
        for r in events:
            self.assertEqual(
                float(r["residuoEstimado"]) < 0.02, bool(int(r["aceptado"]))
            )
        with (HERE / "Perdidas665.csv").open() as f:
            checks = {(r["general"], r["filtro"]): r for r in csv.DictReader(f)}
        for k, lo, hi in (
            ("hasta_6_excluido", 0, 6),
            ("6_a_8", 6, 8.01),
            ("7_5_a_8", 7.5, 8.01),
        ):
            group = [r for r in events if lo <= float(r["verdad"] or -1) < hi]
            self.assertEqual(len(group), int(checks[k, "direccion"]["quedan"]))
            reject = sum(1 - int(r["aceptado"]) for r in group)
            self.assertEqual(reject, int(checks[k, "residuo"]["solo_este_filtro"]))
        controls = [r for r in events if not r["verdad"]]
        self.assertEqual(
            len(controls), int(checks["control", "residuo"]["solo_este_filtro"])
        )
        self.assertFalse(any(int(r["aceptado"]) for r in controls))

    def test_light(self):
        def metrics(name):
            with (HERE / name).open() as f:
                return {
                    (r["camara"], r["caso"], r["ventanaS"]): r
                    for r in csv.DictReader(f)
                }

        a, b, merged = map(
            metrics, ("Color664.csv", "Color665.csv", "Color664y665.csv")
        )
        self.assertEqual(a.keys(), b.keys())
        self.assertEqual(a.keys(), merged.keys())
        for key, row in merged.items():
            self.assertEqual(int(row["familias"]), 3072)
            for k in ["maeSitio609", "maeSitio654", "maeSitio660"]:
                self.assertAlmostEqual(
                    float(row[k]), 0.5 * (float(a[key][k]) + float(b[key][k]))
                )
            self.assertAlmostEqual(
                float(row["maeEspacial609"]), float(row["maeEspacial660"]), places=10
            )

    def test_totals(self):
        with tempfile.TemporaryDirectory() as temp:
            dst = Path(temp)
            shutil.copy(HERE / "Balance665.csv", dst)
            main(dst)
            self.assertEqual(
                (HERE / "Totales665.csv").read_bytes(),
                (dst / "Totales665.csv").read_bytes(),
            )
            with (dst / "Totales665.csv").open() as f:
                rows = list(csv.DictReader(f))
            for r in rows:
                if r["tramo"] == "total" and r["origen"] in ("general", "total"):
                    n = {"general": 9216, "total": 24576}[r["origen"]]
                    self.assertEqual(int(r["llegadas"]), n)
                    self.assertEqual(int(r["controles"]), 6 * n)
                    self.assertEqual(int(r["pendientes"]), n)
                    self.assertEqual(
                        int(r["fp_nuevos"]) + int(r["anticipaciones_nuevas"]), 0
                    )


class Direct(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.doc = json.loads(CAMERA.read_bytes())

    def test_export(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            files = [
                folder / f"{key}.csv"
                for key in [
                    "fusion",
                    "hipotesis",
                    "luz-constante",
                    "componentes",
                    "color",
                ]
            ]
            args = [x for p in files for x in ("--guardar-" + p.stem, p)]
            r = call(CAMERA, "--retirada-us", 4000000, *args)
            self.assertEqual(r.returncode, 0, r.stderr)
            obj = json.loads(r.stdout)
            self.assertEqual(obj["lector"], "674")
            self.assertEqual(lector665.CURRENT, "663C")
            self.assertAlmostEqual(obj["T90_663C_s"], 7.54309, delta=0.001)
            self.assertEqual(obj["muestrasFusion"], 1313)
            for p, n in zip(files, [1313, 101, 1313, 101, 1313], strict=True):
                with p.open() as f:
                    self.assertEqual(len(list(csv.reader(f))), n + 1)
            a = np.loadtxt(files[1], delimiter=",", skiprows=1)
            np.testing.assert_allclose(a[:, 0], np.arange(101) / 10)
            self.assertTrue(((0 <= a[:, 1:]) & (a[:, 1:] <= 1)).all())
            self.assertTrue((a[:, 1] >= a[:, 2]).all())

    def test_prior(self):
        plain = lector665.analyze(self.doc, 4000000, "657P")
        self.assertAlmostEqual(plain["T90_s"], 7.55444, delta=0.001)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "map.csv"
            extra = lector665.analyze(self.doc, 4000000, "657P", hybrid_file=path)
            self.assertEqual({k: extra[k] for k in plain}, plain)
            data = path.read_bytes()
            with self.assertRaises(FileExistsError):
                lector665.analyze(self.doc, 4000000, curves_file=path)
            self.assertEqual(path.read_bytes(), data)
            path = path.with_name("empty.csv")
            with self.assertRaises(ValueError):
                lector665.analyze(self.doc, 4000000, hybrid_file=path, curves_file=path)
            self.assertFalse(path.exists())
            self.assertNotEqual(call(DUAL, "--guardar-fusion", path).returncode, 0)
            self.assertNotEqual(call(DUAL, "--guardar-hipotesis", path).returncode, 0)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
