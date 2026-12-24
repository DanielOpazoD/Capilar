"""Comprobaciones de las ejecuciones reales de GPU y la lectura de sus pesos."""

from hashlib import sha256
import json
import unittest
import numpy as np
import torch
from rutas496 import HERE
from inferir493 import predict


class PruebaNube(unittest.TestCase):
    def setUp(self):
        self.path = HERE / "nube"
        torch.set_num_threads(1)

    def test_integridad(self):
        n = json.loads((self.path / "Nube.json").read_text())
        self.assertTrue(n["verified"])
        self.assertEqual(n["networks"], 16)
        self.assertEqual(n["gpu"], {"NVIDIA L4": 4})
        self.assertEqual(
            n["sources"]["program"],
            sha256((self.path / "entrenar494.py").read_bytes()).hexdigest(),
        )
        self.assertEqual(
            n["sources"]["model"],
            sha256((HERE / "train494.py").read_bytes()).hexdigest(),
        )
        card = json.loads((self.path / "matrices.json").read_text())
        self.assertEqual(card["input"], n["sources"]["input"])
        self.assertEqual(sum(card["ranges"]["entrena"]), 387)
        self.assertEqual(sum(card["ranges"]["verifica"]), 85)
        a, b = (set(card["seeds"][k]) for k in ("entrena", "verifica"))
        self.assertFalse(a & b)
        self.assertLess(max(a | b), 31041001)
        steps = 0
        for i in range(16):
            p = self.path / f"pesos/color{i}.json"
            d = json.loads(p.read_text())
            self.assertEqual(d["index"], i)
            self.assertEqual((d["arm"], d["fold"]), divmod(i, 4))
            self.assertEqual(
                d["sha256"], sha256(p.with_suffix(".npz").read_bytes()).hexdigest()
            )
            for k, s in n["sources"].items():
                self.assertEqual(d[k], s)
            steps += d["steps"]
        self.assertEqual(steps, n["steps"])

    def test_recursos(self):
        r = json.loads((self.path / "Restauracion.json").read_text())
        for k in ("serviceDelta", "roleDelta", "pilotBuckets"):
            self.assertEqual(r[k], 0)
        self.assertEqual(r["removed"], {"jobs": 2, "buckets": 1, "accounts": 1})

    def test_tensores_invalidos(self):
        for x in [
            np.zeros((1, 18, 372)),
            np.empty((0, 19, 372)),
            np.full((1, 19, 372), np.nan),
        ]:
            with self.assertRaises(ValueError):
                predict(x)

    def test_inferencia(self):
        x = np.random.default_rng(494).normal(size=(3, 19, 372)).astype("f")
        base = predict(x)
        separate = predict(x[2:])[0]
        reverse = predict(x[::-1].copy())[::-1]
        for v, u in [*zip(base, reverse, strict=True), (base[-1], separate)]:
            for k in ("event", "late", "point", "before"):
                self.assertAlmostEqual(v[k], u[k], delta=2e-5)
            self.assertEqual(len(v["arms"]), 4)
            self.assertTrue(0 <= v["low"] <= 1 and 0 < v["before"] < 8)
            self.assertTrue(0.5 <= v["q10"] <= v["median"] <= v["q90"] < 10)
            self.assertEqual(len(v["first"]), 4)
            for j, t in enumerate(v["first"]):
                if t:
                    self.assertLessEqual(t + 0.5 * j, 9.75)
                if j and t:
                    self.assertTrue(v["first"][j - 1] and v["first"][j - 1] <= t)
