"""Contratos del lector, separación por familia y reproducibilidad de la lectura."""

import json
import unittest
from unittest.mock import patch

import numpy as np
import torch
from pruebas_selector607 import CAMERA

import ajustar616
import aprender619
from camara619 import adjust, fingerprints
from decision617 import read
from evaluar618 import PLAN
from evaluar619 import PLAN as RETEST
from evaluar619 import PLAN620, PLAN621
from inferir616 import CHECK, HERE, WORK
from lector618 import analyze, predict
from visor618 import _validate


def checked(serie):
    data = json.loads((HERE / "Resultados618.json").read_text())
    return data[serie]["modelos"]


class Regression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(3)

    def test_partitions(self):
        used = set()
        for k in list(PLAN) + list(RETEST) + list(PLAN620) + list(PLAN621):
            with self.assertRaises(ValueError):
                ajustar616.read(k)
            with self.assertRaises(ValueError):
                list(aprender619.data(k))
            if k.startswith("tono"):
                continue
            start, count, _ = (PLAN | RETEST | PLAN620 | PLAN621)[k]
            ids = set(range(start, start + count))
            self.assertFalse(used & ids)
            used |= ids
        for k in CHECK:
            with self.assertRaises(ValueError):
                ajustar616.data(k)

    def test_input(self):
        for value in (None, -1, 4_000_000):
            self.assertIsNone(analyze({}, value)["T90_s"])
        with self.assertRaises(ValueError):
            analyze({}, 0, "otra")
        with self.assertRaises(TypeError):
            analyze(None, 0)
        self.assertIsNone(analyze(json.loads(CAMERA.read_bytes()), 12_000_000)["T90_s"])

    def test_limits(self):
        t = np.array([0.0, 0.5, 7.95, 7.9, 7.2, 6.0, 3.0, 4.0])
        s = np.ones_like(t)
        valid = t > 0
        valid[-2] = False
        d = np.array([0.01, 0.47, 8.034, 8.0, 7.18, 5.95, 3.0, 4.0])
        rank = np.full(len(t), 4.0)
        rank[-1] = np.nan
        old = {"residual": s, "time": t}
        new = {"t": t, "residual": 1 - s, "worst": s * 6}
        new["worst"][5] = 4
        b = t.copy()
        b[4:6] = np.nan
        with (
            patch("decision617.decide", return_value=b),
            patch("decision617.combine", return_value=(d, rank)),
        ):
            with self.assertRaises(ValueError):
                read(t, s, valid, old, new, "xxx")
            for mode in ("618", "617S", "617T", "617B"):
                actual = read(t, s, valid, old, new, mode)
                self.assertTrue(np.isnan(actual[[0, 2, 6, 7]]).all())
                self.assertAlmostEqual(actual[3], 8.0)
                self.assertEqual(np.isfinite(actual[4]), mode in ("618", "617B"))
                self.assertEqual(np.isfinite(actual[5]), mode == "617B")

    def test_identity(self):
        from desafio594 import family

        fam = family(6699999)
        control = next(i for i in fam if i[0] == "copia")
        x = np.stack([np.array(fam[0][3]), np.array(control[3])])
        y = np.stack([fam[0][4], control[4]])
        p = np.stack([fam[0][5], control[5]])
        np.testing.assert_array_equal(x[0], x[1])
        a = fingerprints(x, y, p)
        np.testing.assert_allclose(a[0], a[1], atol=0.00005)
        self.assertEqual(predict(*fam[0][3:6])[0], predict(*control[3:6])[0])

    def test_delay(self):
        d = np.array([np.nan, 7.95, 6.0, 3.1])
        with patch(
            "camara619.correction",
            return_value=(np.array([0.95, 0.999, 0.05, 0.999]), np.ones(4) * 0.8),
        ):
            r = adjust(d, None)
        np.testing.assert_allclose(r, [np.nan, np.nan, 6.0, 3.65], equal_nan=True)

    def test_partial_correction(self):
        from camara619 import partial

        t = np.array([np.nan, 7.91, 7.0, 3.0, 4.0])
        mock = (
            np.array([1.0, 1.0, 0.94, 1.0, 1.0]),
            np.array([0.4, 0.4, 0.5, 0.9, 0.14]),
        )
        with patch("camara619.correction", return_value=mock):
            result = partial(t, None)
        np.testing.assert_allclose(
            result, [np.nan, np.nan, 7.0, 3.3, 4.07], equal_nan=True
        )

    def test_cached_inference(self):
        from nativo594 import read as signals

        from inferir616 import predict as features

        z, q, pos, reason = signals(json.loads(CAMERA.read_bytes()), 4_000_000)
        self.assertFalse(reason)
        args = z[None], q[None], pos[None]
        n = features(*args, camera=True)
        np.testing.assert_allclose(n["camera"], fingerprints(*args), atol=0.00001)

    def test_reject_optical_compensation(self):
        from transferencia602 import family

        from adversario618 import family as adjusted

        for simulator in (family, adjusted):
            row = simulator(7203091)[6]
            self.assertLess(row[2].max(), 0.78)
            self.assertIsNotNone(predict(*row[3:6], "620")[0])
            self.assertIsNone(predict(*row[3:6], "621")[0])

    def test_selection(self):
        from comparar621 import choose
        from seleccion620 import choose as first

        a = json.loads((HERE / "Resultados620.json").read_text())
        self.assertEqual(first(a)["lector"], "617S")
        b = json.loads((HERE / "Resultados621.json").read_text())
        verdict = json.loads((HERE / "Decision621.json").read_text())
        summary = verdict["retrospectiva"]
        self.assertEqual(choose(b, summary), verdict["decision"])
        self.assertEqual(verdict["decision"]["lector"], "621")
        self.assertEqual(set(summary), set(PLAN) | set(RETEST) | set(PLAN620))
        b["normal"]["modelos"]["621"]["fpNuevo"] = 1
        self.assertNotEqual(choose(b, summary)["lector"], "621")

    @unittest.skipUnless(
        (WORK / "tono621_621.npy").is_file(), "Requiere bancos nuevos de 621"
    )
    def test_621_single(self):
        from transferencia602 import family

        from adversario618 import family as adapted

        for k, source in (("tono621", adapted), ("luz621", family), ("swift621", None)):
            d = np.load(WORK / f"{k}_621.npy")
            prev = np.load(WORK / f"{k}_612R.npy")
            before = np.load(WORK / f"{k}_618.npy")
            rows = json.loads((WORK / f"{k}.json").read_text())
            for sel in (
                np.isfinite(d),
                np.isfinite(d) & np.isnan(prev),
                abs(d - before) > 0.015,
                np.isfinite(prev) & np.isnan(d),
            ):
                for i in np.flatnonzero(sel)[:3]:
                    r = rows[i]
                    if source is None:
                        doc = json.loads(
                            (WORK / k / "camara600" / r["id"]).read_bytes()
                        )
                        v = analyze(doc, 4_000_000)["T90_s"]
                    else:
                        orig = source(r["grupo"])[int(r["id"].split(".")[1])]
                        v = predict(*orig[3:6])[0]
                    if np.isfinite(d[i]):
                        self.assertAlmostEqual(v, d[i], delta=0.002)
                    else:
                        self.assertIsNone(v)

    def test_viewer(self):
        _validate(
            json.loads((HERE / "Ejemplos618.json").read_text()),
            json.loads((HERE / "Resultados618.json").read_text()),
        )

    def test_replication(self):
        for name in ("total", *PLAN):
            models = checked(name)
            for mode in ("617S", "617T", "618"):
                a = models[mode]
                self.assertEqual(a["fpNuevo"] + a["anticipaNueva"], 0)
                self.assertEqual(a["fp"] + a["fpEvitado"], models["612R"]["fp"])
        m = checked("total")
        self.assertLess(m["618"]["maeComun"], m["618"]["maeComun612R"])
        self.assertGreater(m["618"]["u2"], m["617S"]["u2"])
        self.assertGreater(m["617B"]["fpNuevo"], 0)
        self.assertEqual(m["618"]["secuencias"], 29216)

    @unittest.skipUnless(
        (WORK / "swift618_618.npy").is_file(), "Requiere la serie del extractor"
    )
    def test_single(self):
        rows = json.loads((WORK / "swift618.json").read_bytes())
        prev = np.load(WORK / "swift618_612R.npy")
        d = np.load(WORK / "swift618_618.npy")
        for mask in (
            np.isfinite(d),
            np.isnan(d),
            np.isfinite(prev) & np.isnan(d),
            [bool(r.get("fallo")) for r in rows],
        ):
            for i in np.flatnonzero(mask)[:4]:
                doc = json.loads(
                    (WORK / "swift618/camara600" / rows[i]["id"]).read_bytes()
                )
                actual = analyze(doc, 4_000_000, "618")["T90_s"]
                if np.isfinite(d[i]):
                    self.assertAlmostEqual(actual, d[i], delta=0.002)
                else:
                    self.assertIsNone(actual)


if __name__ == "__main__":
    unittest.main()
