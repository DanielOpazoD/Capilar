"""Pruebas de inferencia sin acceso a las etiquetas de los bancos nuevos."""

import unittest

import numpy as np
import torch

from banco366 import B
from fisica368 import kinetic
from intermedio368 import verify_cache
from perfiles366 import TAGS, cache_dir, get
from politica369 import allow_long, allow_short, choose
from red367 import ARMS, SEEDS, decode, input_data
from revision370 import refine, verify


class Motor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        verify()
        torch.set_num_threads(1)
        _, x = get("oldFactor")
        cls.rx = {k: v[:8] for k, v in x.items()}

    def test_independencia(self):
        one = {k: v[1:2] for k, v in self.rx.items()}
        for arm in [*ARMS, "barajado"]:
            multi = decode(input_data(self.rx), arm)
            single = decode(input_data(one), arm)
            for name in ("t", "d", "p8", "event"):
                np.testing.assert_allclose(multi[name][1], single[name][0], atol=1.0e-4)
            self.assertTrue(np.all((multi["d"] >= 0) & (multi["d"] <= 1)))
            np.testing.assert_allclose(multi["prob"].sum(1), 1, atol=2.0e-6)

    def test_constante(self):
        flat = {k: np.zeros_like(v) for k, v in self.rx.items()}
        got = decode(input_data(flat))
        self.assertTrue(all(np.isfinite(x).all() for x in got.values()))
        for row in kinetic(flat):
            self.assertAlmostEqual(row["evidence"], 0.0)
        self.assertIsNone(choose({"valid": False}, {}, None, {}, "candidato")[0])

    def test_detector(self):
        m = {
            "valid": True,
            "eligible": True,
            "start": 5.0,
            "rank": 0.9,
            "coherence": 0.8,
            "optical": 0.2,
            "clock": 7.0,
        }
        p = {"codec": 0.4, "loss": False}
        e = {
            "clock": 6.9,
            "high": 7,
            "strong": 5,
            "pmax": 0.3,
            "upper": 0.07,
            "distance": 0.35,
            "advance": 0.05,
            "low8": 0.08,
            "pmin": 0.1,
        }
        self.assertTrue(allow_short(m, e, False))
        for change in (
            {"clock": 7.5},
            {"high": 7.5},
            {"strong": 4},
            {"upper": 0.101},
            {"pmax": 0.55},
        ):
            self.assertFalse(allow_short(m, dict(e, **change), False))
        for change in ({"codec": None}, {"loss": True}):
            self.assertIsNone(choose(m, dict(p, **change), None, e, "candidato")[0])
        d = dict(e, clock=8.7, low8=0.12, pmin=0.75)
        v, _ = choose(m, p, None, d, "candidato")
        self.assertEqual(v, {"t": None, "side": 1, "at": 14.9})
        for change in (
            {"low8": 0.1},
            {"advance": 0.01},
            {"pmin": 0.4},
            {"upper": 0.099},
        ):
            self.assertFalse(allow_long(m, dict(d, **change), False))

    def test_revision(self):
        value = {"side": 1, "t": None, "at": 16.0}
        options = {
            "candidato": value,
            "principal": None,
            "estricta": None,
            "cifras": None,
        }
        self.assertIsNone(refine(options, {"pmin": 0.699})[0])
        self.assertEqual(refine(options, {"pmin": 0.7})[0], value)

    def test_manos(self):
        with np.load(B / "aprendizaje.npz", allow_pickle=False) as a:
            x, y = a["pair"].T
            self.assertTrue(np.all(a["seed"][x] == a["seed"][y]))
            self.assertTrue(np.all(a["stop"][y] & ~a["stop"][x]))
            self.assertTrue(np.all(a["mask"][y] & a["mask"][x]))
            self.assertEqual(len(x), 680)
            self.assertEqual(len(set(a["seed"])), 202)
            self.assertEqual(a["mask"].sum(), 2160)
            self.assertEqual(len(SEEDS), 3)

    def test_cache(self):
        for tag in TAGS:
            verify_cache(tag)
        for a, b in (("Examen", "examen"), ("Replica", "replica")):
            self.assertNotEqual(
                str(cache_dir(a)).casefold(), str(cache_dir(b)).casefold()
            )
            verify_cache(b)

    def test_camara(self):
        # Las pruebas de luz usan las mismas observaciones del pulpejo.
        x0, _ = input_data(self.rx)
        x1, _ = input_data(self.rx, delta=0.65)
        self.assertGreater(np.abs(x0 - x1).max(), 0.05)
        g = kinetic(self.rx)
        self.assertTrue(all(r["worst"] <= r["evidence"] <= r["best"] for r in g))


if __name__ == "__main__":
    unittest.main()
