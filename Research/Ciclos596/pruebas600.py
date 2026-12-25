"""Pruebas de la ejecución aislada y la trazabilidad de la comparación."""

import json
import unittest
from hashlib import sha256

import numpy as np
from nativo594 import read

from banco596 import HERE, WORK
from decision598 import combine, criterion, decide, evidence
from inferir597 import load
from lector600 import analyze


class Medicion(unittest.TestCase):
    def test_recibos(self):
        doc = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertEqual((doc["verified"], doc["peak"], doc["steps"]), (True, 4, 96000))
        for i in range(16):
            p = HERE / f"nube/pesos/color{i}.json"
            r = json.loads(p.read_text())
            self.assertEqual(
                (r["index"], r["arm"], r["fold"], r["batch"], r["steps"]),
                (i, i // 4, i % 4, 128, 6000),
            )
            self.assertEqual(
                sha256(p.with_suffix(".npz").read_bytes()).hexdigest(), r["sha256"]
            )
            self.assertFalse(load(i).training)

    def test_rechazo(self):
        doc = json.loads(
            (HERE.parent / "Ciclos590/ejemplos/par-identico.json").read_bytes()
        )
        for instant in (None, 0, False, -10, 35_000_000):
            self.assertIsNone(analyze(doc, instant)["T90_s"])
        self.assertIsNone(analyze({}, 4_000_000)["T90_s"])

    def test_paridad(self):
        rows = json.loads((WORK / "swift.json").read_text())
        rule = criterion()
        with np.load(WORK / "swift_fis.npz") as f:
            q = dict(f)
        p = np.load(WORK / "swift_redes.npy")
        t = decide(evidence(combine(p, rule["grupo"]), q), rule)
        selected = set()
        for i, r in enumerate(rows):
            selected.add(next(j for j, z in enumerate(rows) if z["caso"] == r["caso"]))
        for yes in (True, False):
            selected.update(np.where(np.isfinite(t) == yes)[0][:4].tolist())
        selected.add(int(np.where(~q["valid"])[0][0]))
        for i in sorted(selected):
            file = WORK / "swift/camara600" / rows[i]["id"]
            a = analyze(json.loads(file.read_bytes()), 4_000_000)["T90_s"]
            if np.isfinite(t[i]):
                self.assertAlmostEqual(a, t[i], delta=0.002)
            else:
                self.assertIsNone(a)

    def test_duplicados(self):
        rows = json.loads((WORK / "swift/plan600.json").read_text())
        p = np.load(WORK / "swift_redes.npy")
        copies = 0
        for i, r in enumerate(rows):
            if r["caso"] != "copia":
                continue
            j = next(
                j
                for j, k in enumerate(rows)
                if k["variante"] == "llega" and k["grupo"] == r["grupo"]
            )
            np.testing.assert_allclose(p[i], p[j], rtol=0.0001, atol=0.0001)
            copies += 1
        self.assertEqual(copies, 12)

    def test_ausencia_de_futuro(self):
        doc = json.loads(
            (HERE.parent / "Ciclos590/ejemplos/par-identico.json").read_bytes()
        )
        z, q, pos, err = read(doc, 4_000_000)
        self.assertIsNone(err)
        self.assertEqual(
            (z.shape, q.shape, pos.shape), ((121, 21, 3), (121, 21), (121, 2))
        )


class Confirmacion(unittest.TestCase):
    def test_contraste(self):
        from contraste600 import conservative, extra
        from fisica598 import optics

        rows = json.loads((WORK / "confirmacion.json").read_text())
        rule = json.loads((HERE / "Criterio600R.json").read_text())
        p = np.load(WORK / "confirmacion_redes.npy")
        with np.load(WORK / "confirmacion.npz") as bank:
            x = bank["x"]
        q = optics(x)
        e = evidence(combine(p, rule["grupo"]), q)
        filtered = conservative(e, rule, extra(x, q))
        strict = decide(e, {**rule, "corte": 0.8})
        base = decide(e, rule)
        checks = set()
        for target in (filtered, strict, base):
            checks.update(np.flatnonzero(np.isfinite(target))[:3])
        checks.update(np.flatnonzero(~np.isfinite(base))[:3])
        for i in checks:
            doc = json.loads(
                (WORK / "confirmacion/camara600" / rows[i]["id"]).read_bytes()
            )
            for mode, d in (("estricto", strict), ("600R", filtered)):
                a = analyze(doc, 4_000_000, mode)["T90_s"]
                if np.isfinite(d[i]):
                    self.assertAlmostEqual(a, d[i], delta=0.002)
                else:
                    self.assertIsNone(a)
        self.assertFalse(np.any(np.isfinite(filtered) & ~np.isfinite(base)))

    def test_disjuntos(self):
        matched = set()
        for name in (
            "segunda",
            "alterna",
            "confirmacion",
            "swift",
            "piloto",
            "entrena",
            "verifica",
            "ajuste",
            "replica",
            "externo",
            "optico",
            "camara",
            "dificil",
            "historico",
            "anillo",
        ):
            group = {
                r["grupo"] for r in json.loads((WORK / f"{name}.json").read_text())
            }
            self.assertFalse(group & matched)
            matched.update(group)
