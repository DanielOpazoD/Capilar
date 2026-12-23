"""Pruebas de seguridad estructural y de uso de un único video."""

import json
import unittest

import numpy as np
from tejido343 import load

from ajustar351 import select
from banco348 import B
from forma349 import view
from lector352 import show
from lineal350 import transform
from politica351 import decision, integrate


class Security(unittest.TestCase):
    def setUp(self):
        self.n = {
            "valid": True,
            "snr": 12,
            "fraction": 1,
            "clip": 0,
            "conflict": 0.1,
            "support": 1,
            "minScore": 1.5,
            "disp": 0.05,
            "error": 0.1,
            "pareada": 6,
            "fisica": 6,
            "t": 6.0,
            "start": 3.0,
            "amplitude": 14.0,
            "tail": 0.04,
            "spread": 0.1,
            "score": 3.0,
        }
        self.base = {"side": -1, "t": 7.7, "at": 10.5}
        self.cfg = {"veto": -1, "open": 2, "model": {"fixed": 0.6}}

    def test_identity(self):
        for side, t in [(1, 8.01), (-1, 7.98), (0, 7.8)]:
            o = dict(self.base, side=side, t=t)
            for x in (7.0, 7.999, 8.0, 8.5):
                r, w, _ = decision(o, dict(self.n, t=x), self.cfg)
                if side == 0 or (side > 0) != (x >= 8):
                    self.assertEqual(w, 0)
                self.assertEqual(r["mezcla"]["side"], side)
                self.assertEqual(r["mezcla"]["at"], o["at"])
                self.assertEqual(r["amplio"], r["mezcla"])
        self.assertIn("≥8", show({"t": 9.5, "side": 1}))
        self.assertIn("incierto", show({"t": 8.1, "side": 0}))
        self.assertIn("<8", show({"t": 7.997, "side": -1}))

    def test_admission(self):
        r, _, _ = decision(None, self.n, self.cfg)
        self.assertFalse(any(r.values()))
        for changes in [
            {"valid": False},
            {"snr": 1},
            {"clip": 1},
            {"support": 0.2},
            {"fraction": 0.2},
            {"conflict": 5},
        ]:
            x = dict(self.n, minScore=9, **changes)
            self.assertIsNone(decision(None, x, self.cfg)[0]["amplio"])
            r, w, _ = decision(self.base, x, self.cfg)
            self.assertEqual(w, 0.0)
            self.assertEqual(r["mezcla"], self.base)
            self.assertIsNone(r["filtro"])
        r, _, _ = decision(None, dict(self.n, minScore=5), self.cfg)
        self.assertAlmostEqual(r["amplio"]["at"], 12.9)
        self.assertIsNone(r["mezcla"])
        self.assertIsNone(r["filtro"])

    def test_learning(self):
        rows = [
            (str(i), self.base, dict(self.n, t=5.9 + i / 50), 6.0 + i / 50)
            for i in range(25)
        ]
        cfg = select(rows)
        self.assertEqual(cfg["developmentHands"], 25)
        self.assertNotEqual(cfg["selected"], "0.0")

    def test_single(self):
        rr = json.loads((B / "meta/28301001.json").read_text())
        data = []
        for r in rr:
            a = load(B / "fotos" / (r["key"] + ".json"), r["sha"])
            if a is not None:
                d = view(a)
                d["linear"] = transform(a)
                data.append(d)
        self.assertEqual(len(data), 7)
        for k in ("shape", "plain", "linear"):
            x = np.stack([d[k] for d in data])
            self.assertTrue(np.isfinite(x).all())
            self.assertEqual(x.shape, (7, 38, 33))
        z = {k: np.array([a[k] for a in data]) for k in data[0]}
        z["valid"] = np.ones(7, bool)
        self.assertNotIn("shape", integrate(z, {"t": np.ones(7)})[0])


if __name__ == "__main__":
    unittest.main()
