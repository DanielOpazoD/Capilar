"""Regresión de las señales a iluminación fija y de su independencia entre tomas."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch
from datos602 import generate
from dominio596 import XY

from entrenar656 import bank_data
from inferir654 import HERE, WEIGHTS, maps, model, predict
from nube.empaquetar654 import pack
from perfil656 import CORE, FIELDS, extract, profile
from perfil656 import WEIGHTS as SCALES
from red654 import WIDTH, fingerprint


class Optical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        _, obs = generate(("general", 987078))
        cls.args = [obs[k] for k in ("z", "q", "pos")]

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                pack(Path(d)), json.loads((HERE / "nube/Manifest654.json").read_bytes())
            )

    def test_training(self):
        for bank in ["g652tono", "e658base", "h659deriva"]:
            with self.assertRaises(ValueError):
                bank_data(bank)
        cards = [
            json.loads((WEIGHTS / f"color{i}.json").read_bytes()) for i in range(4)
        ]
        for offset in [0, 2]:
            a, b = cards[offset : offset + 2]
            for key in (
                "steps",
                "families",
                "seed",
                "first",
                "batch",
                "input",
                "program",
                "model",
            ):
                self.assertEqual(a[key], b[key])
            self.assertFalse(a["regional"])
            self.assertTrue(b["regional"])
            self.assertNotEqual(a["sha256"], b["sha256"])

    def test_shapes(self):
        x = fingerprint(*map(torch.from_numpy, self.args))
        self.assertEqual(x.shape, (8, 101, WIDTH))
        self.assertTrue(torch.isfinite(x).all())
        self.assertEqual(extract(*self.args).shape, (8, len(FIELDS)))
        self.assertEqual(len(FIELDS), len(set(FIELDS)))
        with self.assertRaises(ValueError):
            predict(self.args[0][:1], *self.args[1:])

    def test_spatial(self):
        z = self.args[0].astype(float)
        x, y = XY.T
        plane = np.stack([np.ones(21), x, y], axis=1)
        curve = np.stack([x * x, x * y, y * y], axis=1)
        rng = np.random.default_rng(3)
        v = rng.standard_normal((8, 121, 3, 3))
        np.testing.assert_allclose(SCALES @ CORE, np.ones(2), atol=1e-12)
        np.testing.assert_allclose(
            profile(z + plane @ v), profile(z), rtol=1e-8, atol=1e-8
        )
        np.testing.assert_allclose(
            profile(z + curve @ v)[:, 18:], profile(z)[:, 18:], rtol=1e-8, atol=1e-8
        )

    def test_individual(self):
        for i in range(4):
            self.assertFalse(model(i, "cpu").training)
        vals, parts, fixed = predict(*self.args, compare=True)
        baseline, regional = maps(*self.args)
        np.testing.assert_allclose(regional, fixed)
        self.assertEqual(regional.shape, (8, 101, 13, 3))
        self.assertFalse(np.allclose(baseline, regional))
        a, p, m = predict(*[q[6:7] for q in self.args])
        self.assertFalse(any(k.startswith("control") for k in a))
        for k, arr in a.items():
            np.testing.assert_allclose(arr, vals[k][6:7], atol=3e-5, err_msg=k)
        np.testing.assert_allclose(p, parts[6:7], atol=1e-5)
        np.testing.assert_allclose(m, fixed[6:7], atol=1e-5)

    def test_bad_input(self):
        z, q, pos = [a.copy() for a in self.args]
        z[1, 5, 1, 0] = np.nan
        q[2, 2, 2] = np.inf
        pos[3:] = np.nan
        ok = predict(z, q, pos)[0]["ok"]
        self.assertEqual(
            ok.tolist(), [True, False, False, True, True, True, True, True]
        )
        np.testing.assert_array_equal(
            extract(z, q, pos)[1:3, FIELDS.index("valid")], [0, 0]
        )


if __name__ == "__main__":
    unittest.main()
