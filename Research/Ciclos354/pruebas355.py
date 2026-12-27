"""Pruebas de estructura, aislamiento y controles negativos en desarrollo."""

import unittest

import numpy as np
import torch

from entrenar355 import alignment, loss
from luz355 import representation, settings
from preparar355 import read
from red355 import Net, predict
from respaldo357 import rank_tail


class Light(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        _, z = read("ajuste")
        cls.z = {k: v[:16] for k, v in z.items()}
        cls.cfg = settings()

    def test_shape(self):
        x = representation(self.z, self.cfg)
        self.assertEqual(x.shape, (16, 38, 36))
        self.assertTrue(np.isfinite(x).all())
        a = representation({k: v[:1] for k, v in self.z.items()}, self.cfg)
        np.testing.assert_allclose(a, x[:1], atol=1e-6)

    def test_no_signal(self):
        z = {k: np.zeros_like(v) for k, v in self.z.items()}
        self.assertTrue(np.isfinite(representation(z, self.cfg)).all())
        self.assertTrue(np.all(rank_tail(z, self.cfg)["advance"] == 0))

    def test_tail(self):
        a = rank_tail(self.z, self.cfg)
        b = rank_tail({k: v[3:5] for k, v in self.z.items()}, self.cfg)
        np.testing.assert_allclose(a["rank"][3:5], b["rank"])
        z = {k: v.copy() for k, v in self.z.items()}
        for k in ("g", "b"):
            z[k][:, 26:] += 10
        self.assertFalse(
            np.allclose(representation(z, self.cfg), representation(self.z, self.cfg))
        )
        np.testing.assert_allclose(
            representation(z, self.cfg, freeze=True),
            representation(self.z, self.cfg, freeze=True),
        )

    def test_alignment(self):
        t = torch.tensor([2.0, 7.0, -1.0, -1.0]).repeat_interleave(4)
        z = {
            "valid": torch.ones(16, dtype=torch.bool),
            "match": torch.zeros(16, dtype=torch.long),
            "t": t,
            "shape": torch.zeros(16, 38),
            "null": torch.arange(16) >= 12,
        }
        p = {"t": t, "event": torch.zeros(16)}
        ideal = alignment(p, z)
        for u in [t * 0 + 4, t + torch.arange(4).repeat(4)]:
            self.assertGreater(alignment(dict(p, t=u), z), ideal)
        net = Net()
        z["valid"][4] = False
        y = net(torch.from_numpy(representation(self.z, self.cfg)))
        obj = alignment(y, z) + loss(y, z)
        obj.backward()
        self.assertTrue(all(torch.isfinite(p.grad).all() for p in net.parameters()))

    def test_decisions(self):
        p = predict(self.z, self.cfg)
        self.assertTrue((p["low"] <= p["t"]).all() and (p["high"] >= p["t"]).all())
        self.assertTrue((p["high8"] >= p["late"]).all())
        self.assertTrue((p["support"] <= p["event"] + 1e-6).all())
        self.assertTrue(np.all(np.isfinite(p["deficit"])))


if __name__ == "__main__":
    unittest.main()
