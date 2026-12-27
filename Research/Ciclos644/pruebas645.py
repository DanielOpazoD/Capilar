"""Separación de las historias durante la lectura y el aprendizaje."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch
from datos602 import generate

from huella647 import spatial
from inferir645 import HERE, WEIGHTS, model, predict
from nube.empaquetar645 import pack
from nube.entrenar645 import teach
from red645 import WIDTH, fingerprint


class Independent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        _, obs = generate(("general", 987066))
        cls.args = [obs[k] for k in ("z", "q", "pos")]

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                pack(Path(d)), json.loads((HERE / "nube/Manifest645.json").read_bytes())
            )

    def test_training(self):
        x = torch.zeros(16, 101, 4)
        x[12:14, :, 0] = 0.05
        phase = torch.ones(16, 101)
        phase[12:14] = 0.85
        labels = teach(x, phase)
        torch.testing.assert_close(labels[0], torch.zeros(101, 4))
        torch.testing.assert_close(labels[12, 0], torch.tensor([0.9, 0, 0, 1.5]))
        torch.testing.assert_close(labels[13], labels[12])
        self.assertEqual(torch.count_nonzero(labels[:12]), 0)

    def test_spatial(self):
        z = self.args[0].astype("d")
        before = spatial(z)
        self.assertEqual(before.shape, (8, 49))
        np.testing.assert_allclose(spatial(z[6:7]), before[6:7], atol=1e-8)
        from dominio596 import XY

        rng = np.random.default_rng(645)
        field = rng.standard_normal((8, 121, 3, 3))
        field = np.column_stack((np.ones(len(XY)), XY)) @ field
        np.testing.assert_allclose(spatial(z + field), before, rtol=1e-9, atol=1e-8)
        with self.assertRaises(ValueError):
            spatial(z[:, :, :20, :])

    def test_input(self):
        x = fingerprint(*map(torch.from_numpy, self.args))
        self.assertEqual(x.shape, (8, 101, WIDTH))
        self.assertTrue(torch.isfinite(x).all())
        with self.assertRaises(ValueError):
            predict(self.args[0][:1], *self.args[1:])

    def test_networks(self):
        for i in range(4):
            self.assertFalse(model(i, "cpu").training)
        c0, c1 = [json.loads((WEIGHTS / f"color{i}.json").read_bytes()) for i in (0, 1)]
        for k in (
            "first",
            "steps",
            "seed",
            "batch",
            "families",
            "width",
            "lateWeight",
            "mixedWeight",
        ):
            self.assertEqual(c0[k], c1[k])
        self.assertNotEqual(c0["rankingWeight"], c1["rankingWeight"])
        self.assertNotEqual(c0["sha256"], c1["sha256"])

    def test_one_scene(self):
        # El caso de mezcla aparece solo, con otros estímulos y por duplicado.
        x, p = predict(*self.args, compare=True)
        y, q = predict(*[v[[6]] for v in self.args])
        z, _ = predict(*[v[[6, 6, 2]] for v in self.args])
        self.assertNotIn("controlScore", y)
        self.assertNotIn("pairedScore", y)
        for k in y:
            np.testing.assert_allclose(x[k][6], y[k][0], atol=5e-5)
            np.testing.assert_allclose(z[k][:2], y[k][0], atol=5e-5)
        np.testing.assert_allclose(p[6], q[0], atol=5e-5)

    def test_missing(self):
        z, q, pos = [v[:1].copy() for v in self.args]
        z[0, 11, 0, 0] = np.nan
        k, _ = predict(z, q, pos)
        self.assertFalse(k["ok"][0])


if __name__ == "__main__":
    unittest.main()
