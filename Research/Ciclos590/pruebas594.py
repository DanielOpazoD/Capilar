"""Integridad de informes y contratos del lector una vez cerradas las decisiones."""

import json
import unittest

import numpy as np

from banco590 import HERE
from decision593 import decisions
from lector594 import analyze


class Resultados(unittest.TestCase):
    def test_nube(self):
        from inferir591 import load

        nube = HERE / "nube"
        self.assertTrue(json.loads((nube / "Nube.json").read_text())["verified"])
        status = json.loads((nube / "Restauracion.json").read_text())
        self.assertEqual(
            (status["serviceDelta"], status["roleDelta"], status["pilotBuckets"]),
            (0, 0, 0),
        )
        for i in range(16):
            self.assertFalse(load(i).training)

    def test_resultados(self):
        data = json.loads((HERE / "Resultados594.json").read_text())
        data.update(json.loads((HERE / "Replica594.json").read_text()))
        for k in ("nuevo", "adverso", "cuadros", "externo", "replica"):
            r = data[k]["union"]
            self.assertEqual(r["nuevos"] + r["anticipaNueva"], 0)
            self.assertEqual(r["llegadas"]["aciertos"], r["llegadas"]["cifras"])
        self.assertEqual(
            sum(
                data[k]["union"]["llegadas"]["aciertos"]
                for k in ("nuevo", "adverso", "replica")
            ),
            84,
        )

    def test_copia(self):
        led = json.loads((HERE / "Luz594-segunda.json").read_text())
        err = [
            r
            for r in led["filas"]
            if r["caso"] == "copia" and r["continua"] is not None
        ]
        self.assertEqual(len(err), 1)
        self.assertTrue(
            any(
                r["caso"] == "llega"
                and r["grupo"] == err[0]["grupo"]
                and abs((r["continua"] or 0) - err[0]["continua"]) < 1e-4
                for r in led["filas"]
            )
        )
        self.assertEqual(led["continua"]["nuevos"], 1)

    def test_correccion(self):
        c = {
            "good": np.ones(2, bool),
            "signal": np.ones(2, bool),
            "score": np.array([1.0, 1.2]),
            "prob": np.ones(2),
            "time": np.array([5.0, 5.0]),
            "net": np.array([5.0, 5.0]),
            "drift": np.zeros(2),
        }
        d = decisions(c, np.array([4.9, np.nan]), 1.045)
        self.assertAlmostEqual(d["union"][0], 4.93)
        self.assertEqual(d["union"][1], 5.0)
        self.assertTrue(np.isnan(d["revision"][1]))

    def test_lector(self):
        f = HERE / "ejemplos" / "par-identico.json"
        a = json.loads(f.read_bytes())
        v = analyze(a, 4000000)
        self.assertEqual(v["centros"], 13)
        self.assertIsNone(v["T90_s"])
        self.assertIsNone(analyze(a, 4000001)["T90_s"])
        a["frames"][121]["issues"] = ["lost"]
        self.assertIsNone(analyze(a, 4000000)["T90_s"])

    def test_faltante(self):
        self.assertIsNone(analyze({}, 4000000)["T90_s"])


if __name__ == "__main__":
    unittest.main()
