"""Pruebas del protocolo, de los lectores por toma y de las familias independientes."""

import json
import unittest

import numpy as np
from banco596 import BLOCKS as PREVIOUS
from banco596 import WORK as PRIOR
from decision598 import combine, criterion, decide, evidence
from lector600 import analyze as prior_camera

from confianza601 import CLASSES, targets, training
from datos601 import BLOCKS, HERE, WORK
from evaluar601 import batch
from lector601 import analyze, audit, camera, lights
from medicion601 import metrics, reliability, report, scalar


class Tiempo(unittest.TestCase):
    def test_límites(self):
        for y, t, m in [
            (1, 1.5, 0.5),
            (4, 4.5, 0.5),
            (5, 5.5, 0.5),
            (6, 6.6, 0.6),
            (7, 6.3, 0.7),
            (8, 7.2, 0.8),
        ]:
            s = scalar(y, t)
            self.assertAlmostEqual(s["margen_s"], m)
            self.assertFalse(s["flexible"])
            self.assertAlmostEqual(s["credito"], 0.5)
        self.assertFalse(scalar(4, 4.5)["estricto"])
        self.assertTrue(scalar(4, 4.499)["estricto"])
        self.assertFalse(scalar(6, 5.5)["estricto"])
        self.assertTrue(scalar(6, 5.5)["flexible"])
        self.assertFalse(scalar(6, 6.62)["flexible"])
        self.assertTrue(scalar(6.62, 6)["flexible"])
        self.assertTrue(scalar(8, 7.21)["flexible"])

    def test_continuidad(self):
        s = metrics(5, np.linspace(5, 6, 1001))
        self.assertTrue((np.diff(s["perdida"]) > 0).all())
        np.testing.assert_allclose(s["credito"][[0, 500, 1000]], [1, 0.5, 0.2])
        np.testing.assert_allclose(s["credito"] + s["perdida"], 1)

    def test_sin_referencia(self):
        for y in (0, -1, 8.01, float("nan"), float("inf"), None):
            with self.assertRaises(ValueError):
                scalar(y, 5)
            with self.assertRaises(ValueError):
                scalar(5, y)
        rows = [
            {"caso": k, "verdad": y, "tardio": t}
            for k, y, t in [
                ("llega", 6, None),
                ("llega", 8, None),
                ("mixta", None, None),
                ("sombra", None, None),
                ("pendiente", None, 8.1),
                ("pendiente", None, None),
            ]
        ]
        r = report(rows, np.array([6, np.nan, 5.99, 6.01, 7.99, 7.1]))
        self.assertEqual(
            (r["fp"], r["anticipa"], r["cerca8"], r["adelantoMenor05"]), (2, 2, 1, 1)
        )
        a = r["tramos"]["todas"]
        self.assertEqual(
            (a["n"], a["cifras"], a["mae"], a["creditoTotal"]), (2, 1, 0.0, 50)
        )
        self.assertIsNone(r["tramos"]["limite"]["mae"])
        with self.assertRaises(ValueError):
            targets([{"caso": "sombra", "verdad": 5}])

    def test_frecuencias(self):
        r = reliability([0, 0.5, 0.5, 1], [0, 0, 1, 1])
        self.assertEqual(r["ece"], 0.0)
        self.assertEqual(r["brier"], 0.125)
        self.assertEqual(sum(a["n"] for a in r["grupos"]), 4)
        with self.assertRaises(ValueError):
            reliability([1.01], [1])
        self.assertIsNone(reliability([], []))

    def test_familias(self):
        seen = set()
        for seed, n in [*PREVIOUS.values(), (6040000, 960), *BLOCKS.values()]:
            seedset = set(range(seed, seed + n))
            self.assertTrue(seen.isdisjoint(seedset))
            seen.update(seedset)
        for name in ["examen", "dificil", "alterno", "swift", "segunda"]:
            with self.assertRaises(ValueError):
                training(name, "600")


class Lectores(unittest.TestCase):
    def check(self, a):
        p = a["probabilidadSimulada"]
        self.assertTrue(all(0 <= v <= 1 for v in p.values()))
        self.assertAlmostEqual(sum(p[k] for k in CLASSES), 1)
        self.assertAlmostEqual(p["tejido"], 1 - p["optico"])
        self.assertGreaterEqual(p["tejido"] + 1e-14, p["cruce"])
        self.assertIsNone(audit(a)["evaluacionTemporal"])
        self.assertEqual(audit(a, 3)["T90_s"], audit(a, 7)["T90_s"])
        self.assertEqual(
            audit(a, 3)["probabilidadSimulada"], audit(a, 7)["probabilidadSimulada"]
        )
        json.dumps(a, allow_nan=False)

    def test_600(self):
        file = HERE.parent / "Ciclos590/ejemplos/par-identico.json"
        doc = json.loads(file.read_text())
        a = analyze(file, 4_000_000)
        self.check(a)
        self.assertAlmostEqual(
            a["T90_s"], prior_camera(doc, 4_000_000)["T90_s"], places=4
        )
        self.assertTrue(a["cercaDe8"])
        doc.update(verdad=3.0, caso="sombra", grupo=0)
        self.assertEqual(a, camera(doc, 4_000_000))

    def test_588B(self):
        from lector588 import file

        for name in ("llega", "testigos"):
            path = HERE.parent / "Ciclos584/ejemplos" / (name + ".npz")
            a = analyze(path)
            self.check(a)
            prior = file(path)["candidatoT90"]
            if prior is None:
                self.assertIsNone(a["T90_s"])
                self.assertIsNone(audit(a, 5)["evaluacionTemporal"])
                self.assertIsNone(a["cercaDe8"])
            else:
                self.assertAlmostEqual(a["T90_s"], prior, delta=1.0e-4)

    def test_incompletas(self):
        with np.load(HERE.parent / "Ciclos584/ejemplos/llega.npz") as f:
            t, l, b = f["tiempo"], f["luz"], f["brillo"]
        bad = l.copy()
        bad[50, 10] = 0
        for out in (
            lights(t + 0.01, l, b),
            lights(t, bad, b),
            lights(t, l[:90], b),
            lights(t, l, b * np.nan),
            camera({}, None),
        ):
            self.assertIsNone(out["T90_s"])
            self.assertIsNone(out["probabilidadSimulada"])
            self.assertIsNone(out["cercaDe8"])


@unittest.skipUnless((WORK / "examen_redes.npy").exists(), "requiere matrices nuevas")
class Integracion(unittest.TestCase):
    def test_pares_indistinguibles(self):
        rows, p, d, v, _ = batch("alterno", "600")
        self.assertEqual(len(rows), 320 * 8)
        self.assertTrue((targets(rows)[::8] == 0).all())
        self.assertTrue((targets(rows)[3::8] == 3).all())
        np.testing.assert_array_equal(v[::8], v[3::8])
        np.testing.assert_allclose(p[::8], p[3::8], atol=0.0001)
        np.testing.assert_allclose(d[::8], d[3::8], atol=0.0001, equal_nan=True)

    def test_sin_cambio_de_decision(self):
        for key in ("examen", "dificil", "alterno"):
            for model in ["600"] if key == "alterno" else ["588B", "600"]:
                rows, p, d, v, _ = batch(key, model)
                n = BLOCKS[key][1]
                self.assertEqual(len({r["grupo"] for r in rows}), n)
                self.assertTrue(np.isnan(p[~v]).all())
                self.assertFalse(np.isfinite(d[~v]).any())
                np.testing.assert_allclose(p[v].sum(1), 1)
                if model == "600":
                    rule = criterion()
                    raw = np.load(WORK / f"{key}_redes.npy")
                    with np.load(WORK / f"{key}_fis.npz") as f:
                        q = dict(f)
                    prior = decide(evidence(combine(raw, rule["grupo"]), q), rule)
                else:
                    z = np.load(WORK / f"{key}_588b.npy")
                    prior = np.where(z[:, 102] > 0, z[:, 103], np.nan)
                np.testing.assert_array_equal(prior, d)

    def test_paridad_activa(self):
        _, p, d, v, _ = batch("examen", "588B")
        idx = [
            np.flatnonzero(v & np.isfinite(d))[0],
            np.flatnonzero(v & np.isnan(d))[0],
        ]
        with np.load(WORK / "examen_entrada.npz") as f:
            l, b = f["light"][idx], f["bright"][idx]
        for j, i in enumerate(idx):
            a = lights(np.arange(101) / 10, l[j], b[j])
            self.assertEqual(a["T90_s"] is None, np.isnan(d[i]))
            if a["T90_s"] is not None:
                self.assertAlmostEqual(a["T90_s"], d[i], delta=0.0002)
            np.testing.assert_allclose(
                [a["probabilidadSimulada"][k] for k in CLASSES], p[i], atol=0.0003
            )

    @unittest.skipUnless((PRIOR / "swift.json").exists(), "requiere la serie de 600")
    def test_paridad_swift(self):
        rows, p, d, v, _ = batch("swift", "600")
        for mask in (v & np.isfinite(d), v & np.isnan(d), ~v):
            for i in np.flatnonzero(mask)[:3]:
                path = PRIOR / "swift/camara600" / rows[i]["id"]
                a = analyze(path, 4_000_000)
                self.assertEqual(a["T90_s"] is None, np.isnan(d[i]))
                if a["T90_s"] is not None:
                    self.assertAlmostEqual(a["T90_s"], d[i], delta=0.0002)
                if v[i]:
                    np.testing.assert_allclose(
                        [a["probabilidadSimulada"][k] for k in CLASSES],
                        p[i],
                        atol=0.0003,
                    )
                else:
                    self.assertIsNone(a["probabilidadSimulada"])
