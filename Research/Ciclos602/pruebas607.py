"""Contratos de señales, inferencia aislada, selección sin fuga y conservación de controles."""

import json
import unittest

import numpy as np
from lector601 import audit

from datos602 import BLOCKS, HERE, WORK
from decision605 import cached
from decision607 import read607
from elegir605 import development
from evaluar607 import collect
from lector607 import MODES, analyze, predict_signal
from pares607 import paired
from pares607 import predict as comparator
from red604 import predict, training
from repetir607 import TRIALS
from trayectoria603 import trace


class Signal(unittest.TestCase):
    def test_partition(self):
        seen = set()
        for k, (start, n) in {**BLOCKS, **TRIALS, "amplia": (6100000, 4096)}.items():
            new = set(range(start, start + n))
            self.assertFalse(seen & new)
            seen |= new
            if k in ("valida", "ajusta", "aprende", "amplia"):
                continue
            for fn in (training, paired, development):
                with self.assertRaises(ValueError):
                    fn(k)

    def test_absent(self):
        for mode in MODES:
            for obj, release in [({}, 4000000), ({}, None), ({}, -10)]:
                a = analyze(obj, release, mode)
                self.assertIsNone(a["T90_s"])
                self.assertIsNone(a["probabilidadSimulada601"])
                self.assertIsNone(a["cercaDe8"])
        with self.assertRaises(ValueError):
            analyze({}, 4000000, "otro")

    def test_solo_una_toma(self):
        doc = json.loads(
            (HERE.parent / "Ciclos590/ejemplos/par-identico.json").read_bytes()
        )
        for mode in MODES:
            a = analyze(doc, 4000000, mode)
            b = analyze(
                {**doc, "verdad": 2.1, "id": 504, "caso": "mixta", "grupo": 1},
                4000000,
                mode,
            )
            self.assertEqual(a, b)
            self.assertEqual(a["T90_s"], audit(a, 2.3)["T90_s"])
            self.assertIsNone(audit(a)["evaluacionTemporal"])
            json.dumps(a, allow_nan=False)
            if a["T90_s"] is not None:
                self.assertTrue(0 < a["T90_s"] <= 8)
                self.assertEqual(a["cercaDe8"], a["T90_s"] >= 7.2)
        self.assertIsNone(analyze(doc, 12000000, "607")["T90_s"])

    def test_comparador(self):
        # Dos pacientes simulados idénticos deben dar lo mismo incluso en otro orden.
        from datos602 import family
        from extraer602 import capture, original

        fam = family("copias", 6079600)
        x = np.stack([capture(*a[3:6]) for a in fam])
        c = np.stack([trace(a[3]) for a in fam])
        q = original(x[:, :, :32])["f"]
        for f in (comparator, lambda x, c, q: predict(x, c, q, 3)):
            a = f(x, c, q)
            b = f(x[::-1].copy(), c[::-1].copy(), q[::-1].copy())
            np.testing.assert_allclose(a, b[::-1], atol=0.0001)
            np.testing.assert_allclose(a[0], a[3], atol=0.0001)
            np.testing.assert_allclose(a[:1], f(x[:1], c[:1], q[:1]), atol=0.0001)

    def test_abstencion(self):
        r = {"base": np.zeros(1, dtype=bool), "net": np.array([7.7])}
        z = np.zeros((1, 4, 3, 9))
        z[:, :, :, [0, 6]] = 1.0
        p = np.ones(1)
        self.assertTrue(np.isnan(read607(r, z, p, p)).all())
        r["base"][:] = True
        self.assertEqual(read607(r, z, p, p).item(), 7.7)
        z[:, :, :, 7] = 0.5
        self.assertTrue(np.isnan(read607(r, z, p, p)).all())


@unittest.skipUnless((WORK / "nueva_par.npy").exists(), "requiere segunda serie")
class Reproduction(unittest.TestCase):
    def test_estabilidad(self):
        for name in ["nueva", "otrasLuces", "copias", "swiftB", "historico"]:
            if not (WORK / (name + "_par.npy")).exists():
                continue
            meta, out, _, _ = collect(name)
            r, z, p = cached(name)
            a = np.load(WORK / (name + "_par.npy"))
            self.assertEqual(len(meta), len(a))
            trial = read607(
                {**r, "c588b": np.ones(len(a)), "c600": np.zeros(len(a))}, z, p, a
            )
            np.testing.assert_array_equal(out["607"], trial)
            for d in out.values():
                self.assertFalse(np.isfinite(d[~r["valid"]]).any())
                self.assertFalse(np.any((d <= 0) | (d > 8)))
            if name == "copias":
                np.testing.assert_array_equal(a[::8], a[3::8])
            self.assertTrue(
                np.array_equal(
                    np.isfinite(out["607"]) & np.isfinite(out["607S"]),
                    np.isfinite(out["607S"]),
                )
            )

    def test_aislada(self):
        for name in ("nueva", "otrasLuces", "copias"):
            _, out, _, _ = collect(name)
            with np.load(WORK / name / "raw00000.npz") as f:
                z, q, p = (f[k] for k in ["z", "q", "pos"])
            for i in [0, 2, 6, 7, 8, 16]:
                t, _, _ = predict_signal(z[i], q[i], p[i], "607")
                if np.isnan(out["607"][i]):
                    self.assertIsNone(t)
                else:
                    self.assertAlmostEqual(t, out["607"][i], delta=0.001)

    @unittest.skipUnless((WORK / "swiftB_par.npy").exists(), "requiere Swift B")
    def test_swift(self):
        meta, out, _, _ = collect("swiftB")
        self.assertEqual(len(meta), 1568)
        self.assertEqual(len({r["grupo"] for r in meta}), 128)
        self.assertFalse({r["grupo"] for r in meta} & set(range(61000, 61064)))
        good = np.isfinite(out["607"])
        idx = np.r_[np.flatnonzero(good)[:5], np.flatnonzero(~good)[:5]]
        for i in idx:
            d = json.loads((WORK / "swiftB/camara600" / meta[i]["id"]).read_bytes())
            for mode in MODES:
                a = analyze(d, 4000000, mode)
                if np.isnan(out[mode][i]):
                    self.assertIsNone(a["T90_s"])
                else:
                    self.assertAlmostEqual(out[mode][i], a["T90_s"], delta=0.002)


if __name__ == "__main__":
    unittest.main()
