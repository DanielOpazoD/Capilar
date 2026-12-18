"""Pruebas sobre los pesos publicados y, cuando están presentes, sobre los bancos locales completos."""

import unittest

import numpy as np
import torch
from evaluar61 import score
from relevo67 import read
from trayectoria67 import clock

from banco68 import HERE, ROOT, TEST, sha
from decisiones68 import POLICY, apply, manifest
from entregar68 import load, partitions
from evaluar68 import summarize
from inferir68 import load as models
from inferir68 import run
from lector68 import Lector68
from replica68 import REPS

LOCAL = (ROOT / "otro_giro-lecturas.json").is_file()


class Contratos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.cfg = read(POLICY)
        cls.primary = read(HERE / "Resultados.json")
        cls.extra = read(HERE / "Replica.json")

    def test_firmas_y_seleccion(self):
        self.assertEqual(self.cfg["sources"], manifest())
        self.assertEqual(self.primary["policySHA"], sha(POLICY))
        self.assertEqual(self.extra["policySHA"], sha(POLICY))
        cards = read(HERE / "Entrenamiento.json")
        self.assertEqual([v["selected"] for v in cards], [4680, 2520, 2520])
        self.assertEqual(sum(v["examples"] for v in cards), 2073600)
        self.assertTrue(
            all(v["input"] == read(HERE / "Nube.json")["training"]["sha256"] for v in cards)
        )
        self.assertEqual(read(HERE / "Contraste-replica.json")["policy"], sha(HERE / "Contraste.json"))

    def test_no_cambiar_una_cifra_previa(self):
        prev = dict(at=7.0, onset=2.0, t90=4.31)
        self.assertIs(prev, apply(prev, None, self.cfg["rule"]))
        self.assertIsNone(apply(None, [None] * 5, self.cfg["rule"]))

    def test_invariancia_y_memoria_corta(self):
        m = models("cpu")
        rng = np.random.default_rng(68915)
        x = rng.uniform(10, 240, (2, 49, 40, 3)).astype("f")
        ref = x[:, 0].copy()
        base = run(m, x, ref)
        x[:, 32:] = 120.0
        for other in (run(m, x, ref), run(m, x[:, :32], ref)):
            for k in base:
                np.testing.assert_allclose(
                    base[k][:, :, :32], other[k][:, :, :32], atol=0.0002, rtol=0.00002
                )
        x[:, :28] = 60.0
        after = run(m, x, ref)
        for k in ("delta", "d", "noise"):
            np.testing.assert_allclose(base[k][:, :, 31], after[k][:, :, 31], atol=0.0002, rtol=0.00002)

    def test_criterio_de_error_y_anticipo(self):
        e = dict(at=9.0, t90=5.5)
        self.assertTrue(score(dict(T=None, start=3), e)["fp"])
        self.assertTrue(score(dict(T=6.1, start=3), e)["early"])
        self.assertFalse(score(dict(T=6, start=3), e)["hit"])
        self.assertTrue(score(dict(T=5.99, start=3), e)["hit"])

    def test_abstencion_y_datos_invalidos(self):
        reader = Lector68("cpu")
        self.assertFalse(reader.active)
        self.assertIsNone(reader.medir(None, None, previo=None))
        with self.assertRaises(ValueError):
            reader.reconstruir(np.zeros((7, 80, 48, 3)), np.arange(7))
        self.assertIsNone(reader.reconstruir(np.zeros((7, 80, 48, 3), np.uint8), np.arange(7) * 0.5))
        self.assertEqual(
            {k for k, v in self.primary["criteria"].items() if not v}, {"slowCoverage", "slowHits"}
        )

    def test_metricas_con_denominadores(self):
        for obj, b, c, h, neg in [(self.primary, 82, 87, 54, 7), (self.extra, 90, 94, 54, 10)]:
            all_ = obj["overall"]
            self.assertEqual(all_["newFP"], [])
            self.assertEqual(all_["hands"], 336)
            for k, v in (("base", b), ("color", c)):
                group = all_["total"][k]
                self.assertEqual(
                    (group["valid"], group["crossings"], group["controls"], group["fp"]),
                    (v, 672, 1344, neg),
                )
                self.assertAlmostEqual(group["coverage"], v / 672)
                self.assertEqual(all_["slow"][k]["valid"], 18)
            self.assertEqual(all_["total"]["color"]["hit"], h)
            self.assertEqual(
                sum(obj["matches"][k]["decoded"] for k in (TEST if obj is self.primary else REPS)), 2016
            )
            for v in obj["matches"].values():
                self.assertEqual(v["mismatches"], [])
                self.assertEqual(v["added"], v["samePrefix"])

    def test_no_ocultar_perdida_de_discriminacion(self):
        o = self.primary["optics"]
        self.assertLess(o["all"]["reconstruido_all"], o["all"]["quieto_all"])
        self.assertLess(o["slowPairs"]["reconstruido"]["greater"], o["slowPairs"]["camara"]["greater"])
        for component in o["effects"].values():
            self.assertEqual(component["pairs"], 512)
            self.assertLess(component["reconstruido"], component["camara"])
        self.assertIsNone(read(HERE / "Contraste.json")["selection"]["weight"])
        self.assertEqual(self.primary["regenerated"], 32)

    @unittest.skipUnless(LOCAL, "Requiere simulaciones locales")
    def test_sin_solapamiento(self):
        self.assertEqual(partitions(), self.primary["partitions"])
        allkeys = {}
        for k in (*self.primary["partitions"], *REPS):
            for v in load(k):
                for key in ("seed", "sha", "key"):
                    self.assertEqual(allkeys.setdefault((key, v[key]), k), k)

    @unittest.skipUnless(LOCAL, "Requiere simulaciones locales")
    def test_recalculo_por_identidad(self):
        for keys, report in ((TEST, self.primary), (REPS, self.extra)):
            rows = []
            for k in keys:
                trials = load(k, "-evidencia")["trials"]
                for r, b, v in zip(load(k, "-lecturas"), load(k, "-previo"), trials, strict=True):
                    self.assertEqual((r["key"], r["key"]), (v["key"], b["key"]))
                    event = apply(b["event"], v["votes"], self.cfg["rule"])
                    self.assertEqual(score(r, event), r["color"])
                    self.assertFalse(r["newFP"])
                    if r["new"]:
                        self.assertLessEqual(r["at"] - r["onset"], 10)
                        self.assertLessEqual(r["at"] - r["start"], 10.00001)
                    rows.append(r)
            self.assertEqual(summarize(rows), report["overall"])

    @unittest.skipUnless(LOCAL, "Requiere simulaciones locales")
    def test_visible_sin_inventar_color_oculto(self):
        reader = Lector68()
        with np.load(ROOT / "examen/2505102.npz") as a:
            x = a["rgb"][2]
        r = load("examen")[101 * 6 + 2]
        result = reader.reconstruir(x, clock(len(x), r["fps"]))
        self.assertEqual(result["rgb"].shape, (len(x), 13, 3))
        self.assertTrue(result["visible"].any())
        self.assertTrue(np.isnan(result["rgb"][~result["visible"]]).all())
        self.assertTrue(np.isfinite(result["rgb"][result["visible"]]).all())
        self.assertFalse(result["visible"][result["t"] < result["onset"] + 0.6].any())
        self.assertIsNone(reader.medir(x, clock(len(x), r["fps"]), previo=None))
        self.assertAlmostEqual(
            reader.candidato(x, clock(len(x), r["fps"]), previo=None)["t90"], 3.55432, places=3
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
