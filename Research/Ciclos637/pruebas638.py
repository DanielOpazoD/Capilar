"""Geometría, control temporal y aislamiento. Datos aleatorios y sintéticos."""

import hashlib
import json
import unittest

import numpy as np
import torch
from dominio596 import XY

from inferir638 import HERE, WEIGHTS, predict
from red638 import WIDTH, Witness, fingerprint


def sample():
    rng = np.random.default_rng(202638)
    z = rng.normal(0.0, 0.012, (4, 121, 21, 3)).astype("f")
    z[:, 20:, :13, 0] -= np.exp(-0.04 * np.arange(101))[None, :, None]
    q = np.ones(z.shape[:-1], "f")
    pos = np.full((4, 121, 2), np.nan, dtype="f")
    return z, q, pos


class Geometry(unittest.TestCase):
    def test_illumination(self):
        z, q, pos = map(torch.as_tensor, sample())
        coords = torch.tensor(XY, dtype=z.dtype)
        torch.manual_seed(638)
        plane = (
            torch.randn(4, 121, 1, 3) * 0.1 + coords @ torch.randn(4, 121, 2, 3) * 0.1
        )
        u = fingerprint(z, q, pos)
        v = fingerprint(z + plane, q, pos)
        self.assertEqual(u.shape, (4, 101, WIDTH))
        torch.testing.assert_close(u[:, :, 99:], v[:, :, 99:], atol=5e-5, rtol=1.0e-5)
        self.assertGreater(float((u[:, :, 96] - v[:, :, 96]).abs().mean()), 0.01)
        with torch.no_grad():
            net = Witness().eval()
            self.assertTrue(all(torch.isfinite(t).all() for t in net(u)))

    def test_crossing(self):
        from nube.entrenar638 import late_target, mix_target

        t = torch.arange(101)[None] / 10
        phase = torch.minimum(torch.ones_like(t), t * 0.9 / 8.32).repeat(16, 1)
        phase[12:14] = phase[12:14].clamp_max(0.83)
        target = mix_target(phase)
        self.assertAlmostEqual(float(late_target(phase)[0]), 8.32, places=5)
        self.assertFalse(bool(target[:12].any()))
        self.assertFalse(bool(target[:, 0:74].any()))
        self.assertEqual(float(target[12, -1]), 1.0)
        self.assertTrue(torch.equal(target[12], target[13]))

    def test_provenance(self):
        archive = json.loads((HERE / "nube/Manifest638.json").read_text())
        for file in [HERE / "red638.py", HERE / "nube/entrenar638.py"]:
            self.assertEqual(
                archive[file.name], hashlib.sha256(file.read_bytes()).hexdigest()
            )

    @unittest.skipUnless((WEIGHTS / "color3.npz").is_file(), "Sin pesos locales")
    def test_standalone(self):
        z, q, p = sample()
        z[1] = z[0]
        z[2, 4, 2, 0] = np.nan
        q[3, 0, 1] = np.nan
        h, y = predict(z, q, p, compare=True)
        one, first = predict(z[:1], q[:1], p[:1])
        np.testing.assert_array_equal(h["ok"], [True, True, False, False])
        self.assertNotIn("trained", one)
        self.assertNotIn("control", one)
        for k, v in one.items():
            np.testing.assert_allclose(np.repeat(v, 2), h[k][:2], atol=2e-4, rtol=2e-5)
        np.testing.assert_allclose(y[0], first[0], atol=3e-5)
        self.assertEqual(y.shape, (4, 101, 3))


if __name__ == "__main__":
    unittest.main()
