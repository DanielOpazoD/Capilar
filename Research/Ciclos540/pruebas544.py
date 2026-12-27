"""Pruebas de aislamiento de las mediciones."""

import unittest, json
from hashlib import sha256
import numpy as np
from rutas544 import HERE
from inferir543 import predict
from decision544 import choose
from analisis544 import anatomy
from grupos544 import GROUPS
from color542 import reconstruct


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with np.load(HERE / "Examen544.npz") as f:
            cls.x = f["x"][:4]

    def test_prefix(self):
        a = self.x.copy()
        a[:, 30:, :140] = 0
        np.testing.assert_allclose(
            predict(a)[:, :, :30], predict(self.x)[:, :, :30], atol=2e-6
        )

    def test_intact(self):
        x = self.x
        a = x[:, :, :99].reshape(*x.shape[:2], 33, 3)
        raw = a[:, :, :, 2]
        w = np.load(HERE / "Rojo542.npy")
        y = reconstruct(x, w)
        np.testing.assert_array_equal(raw[raw < 244], y[raw < 244])
        self.assertTrue((y >= raw).all())

    def test_wrong_finger(self):
        g = np.ones((1, 144, 5))
        g[:, :, 3] = 3
        m = [dict(pre=1, onset=1)]
        self.assertFalse(anatomy(m, g, self.x[:1, :, 140], 2)[0])
        g[:, :, 3] = 0
        self.assertTrue(anatomy(m, g, self.x[:1, :, 140], 2)[0])
        g[:, :, 1] = 0.79
        self.assertFalse(anatomy(m, g, self.x[:1, :, 140], 2)[0])

    def test_ambiguity(self):
        a = np.ones(125)
        for col, v in [(118, 0.3), (119, 0.55), (120, 0.3), (121, 1.0)]:
            a[118:122] = [0.99, 0.99, 0.01, 0]
            a[col] = v
            t, reason = choose(a, [0] * 3)
            self.assertEqual(reason, "contacto")
            self.assertTrue(np.isnan(t))

    def test_splits(self):
        seeds = [s for a in GROUPS.values() for s in a]
        self.assertEqual(len(seeds), len(set(seeds)))

    def test_cloud(self):
        card = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(card["verified"])
        for key, name in [("program", "nube/entrenar543.py"), ("model", "train543.py")]:
            self.assertEqual(
                card["sources"][key], sha256((HERE / name).read_bytes()).hexdigest()
            )
