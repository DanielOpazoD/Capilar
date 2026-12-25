"""Controles de integridad de la evaluación posterior al cierre."""

import functools
import hashlib
import json
import operator
import unittest

import numpy as np

from evaluar582 import STAGES
from lector582 import analyze, read
from observacion576 import HERE, WORK


class Cierre(unittest.TestCase):
    def test_integridad(self):
        seal = json.loads((HERE / "Cierre579.json").read_text())
        for path, digest in seal["archivos"].items():
            self.assertEqual(
                hashlib.sha256((HERE / path).read_bytes()).hexdigest(), digest, path
            )

    def test_etiquetas(self):
        results = json.loads((HERE / "Resultados582.json").read_text())
        self.assertEqual(sum(v["total"] for v in results.values()), 34020)
        for item in results.values():
            self.assertEqual(
                item["total"],
                sum(item[k] for k in ["llegadas", "controles", "pendientes"]),
            )
            for model in item["metodos"].values():
                t = model["bandas"]["todos"]
                self.assertTrue(0 <= t["aciertos"] <= t["cifras"] <= item["llegadas"])
                self.assertGreaterEqual(model["fp"], model["nuevos"])
                self.assertEqual(sum(model["tipos"].values()), model["fp"])
                self.assertEqual(
                    t["aciertos"]
                    - item["metodos"]["c574"]["bandas"]["todos"]["aciertos"],
                    model["ganados"] - model["perdidos"],
                )

    def test_incompleta(self):
        self.assertIsNone(analyze({}, 0)["candidatoExperimentalT90"])
        self.assertIsNone(read(None, None)["candidatoExperimentalT90"])
        self.assertIsNone(read(np.zeros((81, 60)), None)["candidatoExperimentalT90"])

    @unittest.skipUnless(
        (WORK / "cuadros_segunda.npz").exists(), "Requiere bancos completos"
    )
    def test_un_archivo(self):
        for name in ("replica", "cuadros", "relieve"):
            with np.load(WORK / f"{name}_segunda.npz") as f:
                when = f["segundo582"]
                target = f["c582"]
            with np.load(WORK / f"{name}_x.npz") as f:
                x = f["x"]
                z = f["largo"]
            for t in (0, 8, 10):
                for i in np.flatnonzero(when == t)[:2]:
                    result = read(x[i], z[i])
                    self.assertEqual(result["confirmadoAlSegundo"], t or None)
                    if t:
                        self.assertAlmostEqual(
                            target[i], result["candidatoExperimentalT90"], delta=0.0002
                        )
                    if t == 8:
                        self.assertEqual(result, read(x[i], None))
                    if name == "cuadros":
                        file = json.loads((WORK / "cuadros_y.json").read_text())[i][
                            "id"
                        ]
                        doc = json.loads((WORK / "replica" / file).read_text())
                        self.assertEqual(result, analyze(doc, 4000000))

    @unittest.skipUnless(
        (WORK / "cuadros_segunda.npz").exists(), "Requiere bancos completos"
    )
    def test_separacion(self):
        used = set()
        for tag in functools.reduce(operator.iadd, STAGES, []):
            names = {
                str(v["grupo"])
                for v in json.loads((WORK / f"{tag}_y.json").read_text())
            }
            self.assertFalse(names & used)
            used |= names
