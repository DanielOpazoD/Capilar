import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from nube.empaquetar609 import pack
from objetivo608 import family
from reconstruir610 import HERE, PESOS, crossing, optics, projection, restore


class Reconstruction(unittest.TestCase):
    def test_without_anchor(self):
        x = projection(np.zeros((2, 101, 13, 3)))
        self.assertEqual(x.max(), 0)
        np.testing.assert_allclose(crossing(x), 10.1)

    def test_onset(self):
        y = np.zeros((3, 101))
        y[0, 40:] = 0.92
        y[0, 39] = 0.88
        y[1, 50:52] = 0.97
        y[1, 78:] = 0.90
        y[2, 99:] = 1.0
        np.testing.assert_allclose(crossing(y), [3.95, 7.8, 10.1])

    def test_color(self):
        p = np.arange(101)[None, :, None, None] / 100
        x = (1.0 - p) * np.ones((3, 101, 13, 3)) * np.array([0.2, -0.8, 0.6])
        np.testing.assert_allclose(
            projection(x), np.tile(p.reshape(1, 101), (3, 1)), atol=1e-6
        )
        z = np.random.default_rng(42).uniform(size=(8, 121, 1, 3)) * np.ones(
            (8, 121, 21, 3)
        )
        raw, c = optics(z)
        self.assertTrue(raw.any())
        np.testing.assert_allclose(c, 0, atol=1e-6)

    def test_identical(self):
        rows, _ = family("594", 630997)
        a = [np.stack([rows[i][j] for i in [0, 3, 4]]) for j in [3, 4, 5]]
        f, c = restore(*a)
        g, d = restore(*[x[:1] for x in a])
        for key in f:
            self.assertAlmostEqual(f[key][0], f[key][1], delta=1e-5)
            self.assertAlmostEqual(f[key][0], g[key][0], delta=1e-4)
        np.testing.assert_allclose(c["red"][:1], d["red"], atol=1e-4)

    def test_package(self):
        meta = json.loads((HERE / "nube/Nube.json").read_text())
        with tempfile.TemporaryDirectory() as td:
            ids = pack(Path(td))
        self.assertTrue(meta["verified"])
        self.assertEqual(set(meta["sources"].values()), set(ids.values()))
        for i in range(4):
            w = PESOS / f"color{i}.npz"
            card = json.loads(w.with_suffix(".json").read_text())
            self.assertEqual(card["sha256"], hashlib.sha256(w.read_bytes()).hexdigest())
            self.assertEqual(card["steps"], 8200)
            self.assertTrue(all(card[k] == v for k, v in meta["sources"].items()))


if __name__ == "__main__":
    unittest.main()
