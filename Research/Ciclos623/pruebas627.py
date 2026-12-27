"""Regresiones de lectura unitaria, selección y exportación de las tres señales."""

import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from adversario618 import family as adapted
from pruebas_selector607 import CAMERA, DUAL, call
from transferencia602 import family

import ajustar625
import decision626
import decision628
import seleccion627
import seleccion629
from lector627 import CURRENT, analyze, predict
from referencia625 import FOLLOWUP, HERE, TEST, WORK


def load(path):
    return json.loads(path.read_bytes())


class Confirmation(unittest.TestCase):
    def test_families(self):
        from banco629 import PLAN as fresh
        from evaluar627 import PLAN

        def seeds(plan):
            return {i for start, n, _ in plan.values() for i in range(start, start + n)}

        self.assertEqual(set(fresh), set(FOLLOWUP))
        self.assertTrue(seeds(PLAN).isdisjoint(seeds(fresh)))
        for bank in TEST + FOLLOWUP:
            with self.assertRaises(ValueError):
                ajustar625.load(bank)
            with self.assertRaises(ValueError):
                ajustar625.read(bank)

    def test_gate(self):
        # Casos en los que cualquier rescate viola una condición necesaria.
        x = np.ones(10)
        a = {
            "v": x.astype(bool),
            "clock": x.copy(),
            "b": x * np.nan,
            "prior": x * 0.01,
            "spread": x,
            "oldMixed": -x,
        }
        f = {
            "ok": x.astype(bool),
            "worst": 8 * x,
            "dt": x * 0.01,
            "t": x,
            "score": 9 * x,
            "remain": 0.01 * x,
            "spread": x,
            "mixed": -x,
        }
        a["v"][1] = False
        a["clock"][2] = np.nan
        f["ok"][3] = False
        f["remain"][4] = 0.1
        a["prior"][5] = -0.001
        t = x.copy()
        t[6:] = [8.001, 0.0, np.nan, 7.95]
        with (
            patch.object(decision626, "estimate", return_value=(t, x * 5)),
            patch.object(decision628, "estimate", return_value=(t, x * 5)),
        ):
            for mode in decision628.MODES[1:]:
                out = decision628.read(a, f, mode)
                np.testing.assert_array_equal(np.isfinite(out), np.arange(len(x)) == 0)
            for mode in decision626.MODES:
                v = decision626.read(a, f, mode)
                self.assertTrue(np.isnan(v[[1, 2, 3, 6, 7, 8]]).all())

    def test_mixtures(self):
        for src in (family, adapted):
            for group in (7203091, 8205018):
                row = src(group)[6]
                self.assertLess(row[2].max(), 0.9)
                if group == 8205018:
                    self.assertIsNotNone(predict(*row[3:6], "627")[0])
                for mode in decision628.MODES:
                    self.assertIsNone(predict(*row[3:6], mode)[0])

    def test_selection(self):
        for cycle, module in [(627, seleccion627), (629, seleccion629)]:
            data = load(HERE / f"Resultados{cycle}.json")
            saved = load(HERE / f"Decision{cycle}.json")
            self.assertEqual(module.choose(data), saved)
            self.assertEqual(saved["lector"], "626S" if cycle == 627 else CURRENT)
            for key in ("normal", "adaptada"):
                m = data[key]["modelos"][saved["lector"]]
                self.assertEqual((m["fpNuevo"], m["anticipaNueva"]), (0, 0))
                self.assertLessEqual(m["maeComun"] - m["maeComun621"], 0.005)
            for defect in ("fpNuevo", "anticipaNueva", "maeComun"):
                # Nunca esconder una alarma adicional con otra que desaparece.
                m = data["adaptada"]["modelos"]["626S"]
                old = m[defect]
                m[defect] = old + 1
                self.assertFalse(module.choose(data)["elegibles"]["626S"])
                m[defect] = old

    def test_paired_cameras(self):
        from estabilidad629 import samples, summary

        rows = []
        for i in range(40):
            for j, bank in enumerate(("luz629", "tono629")):
                rows.append(
                    {
                        "id": f"{i}.0",
                        "grupo": str(i),
                        "caso": "llega",
                        "T90": "4",
                        "serie": bank,
                        "621": str(4 - j * 0.5),
                        "629": str(4 - j * 0.25),
                    }
                )
        rows[-1]["629"] = ""
        pairs = samples(reversed(rows), "629")
        report = summary(pairs, "629")
        self.assertEqual(report["cuatroCifras"], 39)
        self.assertEqual(report["629"]["soloOrdinaria"], 1)
        self.assertEqual(report["621"]["dosAciertos"], 0)
        self.assertEqual(report["629"]["dosAciertos"], 39)
        self.assertEqual(report["deltaCambioAbsoluto_s"], [-0.25] * 3)
        with self.assertRaises(ValueError):
            samples(rows[:-1], "629")
        with self.assertRaises(ValueError):
            samples(rows + [rows[0]], "629")

    def test_optical_reports(self):
        from visorOptico627 import _validate

        optical = load(HERE / "Optica627.json")
        extra = load(HERE / "Ejemplo628.json")
        self.assertLess(max(extra["curva"]), 0.90)
        self.assertNotIn(extra["id"], [a["id"] for a in optical["ejemplos"]])
        _validate([extra, *optical["ejemplos"]], optical["metricas"])
        self.assertEqual(optical["metricas"]["pares"], 1024)
        self.assertEqual(load(HERE / "CambioLuz627.json")["pares"], 1024)
        self.assertTrue(
            (WORK / "luz627.json").name.casefold() != "CambioLuz627.json".casefold()
        )

    def test_stress_projection_isolated(self):
        from estres629 import project

        rng = np.random.default_rng(629)
        z = rng.normal(size=(2, 121, 21, 3)).astype("f")
        before = z.copy()
        full = project({"z": z})["z"]
        isolated = project({"z": z[:1]})["z"]
        np.testing.assert_array_equal(z, before)
        np.testing.assert_array_equal(full[:, :21], z[:, :21])
        np.testing.assert_array_equal(full[..., 2], z[..., 2])
        np.testing.assert_allclose(full[:1], isolated, atol=1e-6)
        self.assertGreater(np.max(abs(z - full)), 0)

    def test_output(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "curvas.csv"
            # Verificar el 629 archivado aunque cambie el selector global.
            info = analyze(load(CAMERA), 4000000, components=out)
            self.assertAlmostEqual(info["T90_s"], 7.56644, delta=0.001)
            self.assertEqual(info["lector"], CURRENT)
            self.assertEqual(info["muestrasComponentes"], 101)
            with out.open() as fp:
                header, *rows = csv.reader(fp)
            self.assertEqual(len(header), 6)
            grid, raw, tissue, env, cam, error = np.array(rows, float).T
            np.testing.assert_allclose(grid, np.arange(101) / 10)
            np.testing.assert_allclose(raw, tissue + env + cam + error, atol=0.000001)
            saved = out.read_bytes()
            with self.assertRaises(FileExistsError):
                analyze(load(CAMERA), 4000000, components=out)
            self.assertEqual(saved, out.read_bytes())
            new = Path(folder) / "duplicado.csv"
            with self.assertRaises(ValueError):
                analyze(load(CAMERA), 4000000, csv_file=new, components=new)
            self.assertNotEqual(call(DUAL, "--guardar-componentes", new).returncode, 0)
            self.assertFalse(new.exists())

    @unittest.skipUnless(
        (WORK / "swift629_629.npy").is_file(), "Requiere la ejecución completa de 629"
    )
    def test_single(self):
        for bank, source in (
            ("luz629", family),
            ("tono629", adapted),
            ("swift629", None),
        ):
            d = np.load(WORK / f"{bank}_{CURRENT}.npy")
            b = np.load(WORK / f"{bank}_621.npy")
            rows = load(WORK / f"{bank}.json")
            for sel in (
                np.isfinite(d),
                np.isfinite(d) & np.isnan(b),
                np.isfinite(b) & np.isnan(d),
                np.isnan(d),
            ):
                for i in np.flatnonzero(sel)[:2]:
                    r = rows[i]
                    if source:
                        item = source(r["grupo"])[int(r["id"].split(".")[1])]
                        v = predict(*item[3:6])[0]
                    else:
                        v = analyze(
                            load(WORK / bank / "camara600" / r["id"]), 4_000_000
                        )["T90_s"]
                    if np.isfinite(d[i]):
                        self.assertAlmostEqual(v, d[i], delta=0.002)
                    else:
                        self.assertIsNone(v)


if __name__ == "__main__":
    unittest.main()
