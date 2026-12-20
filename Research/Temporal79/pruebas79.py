"""Pruebas de contrato independientes de la ejecución de Google Cloud."""

import unittest
import torch
import numpy as np
import red79
from experto79 import accept, status
from detalle79 import features
from perfiles79 import clocks
from inferir79 import predict


class Tests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(790034)
        torch.set_num_threads(1)

    def test_adjacency(self):
        a = red79.adjacency()
        torch.testing.assert_close(a.sum(-1), torch.ones(13))
        self.assertTrue((a.diag() < 1e-8).all())
        self.assertTrue((a[0, 1:5] > a[0, 5]).all())
        self.assertEqual(int(a[5].argmax()), 1)

    def test_missing_frames(self):
        x = torch.randn(6, 38, 13, 24)
        x[..., 12:15] += 140
        for i in (0, 10, 26):
            net = red79.Net(i).eval()
            z = x.clone()
            z[:, 19:] = float("nan")
            a = predict([net], x, 5.0)
            b = predict([net], z, 5.0)
            np.testing.assert_array_equal(a, b)
            self.assertLess(a[:, :, 19:38].sum(), 1e-8)

    def test_no_virtual_time(self):
        x = torch.randn(6, 38, 13, 24)
        x[..., 12:15] += 140
        label = torch.ones(6, 5)
        label[:, 1] = 0
        truth = torch.zeros(6, 38, 28)
        for i in (0, 10, 26):
            net = red79.Net(i).eval()
            a = red79.loss(net, x, label, truth)
            label[:, 2] = torch.linspace(0.5, 12, 6)
            b = red79.loss(net, x, label, truth)
            torch.testing.assert_close(a, b)
            b.backward()
            self.assertTrue(all(torch.isfinite(p.grad).all() for p in net.parameters()))

    def test_time_independent_of_mass(self):
        a = np.zeros((2, 27, 39))
        a[0, :, 31] = 0.8
        a[1, :, 31] = 0.2
        a[:, :, 38] = 1 - a[:, :, 31]
        t = clocks(a)
        self.assertNotEqual(t[0, 0], t[1, 0])
        self.assertEqual(t[0, 2], t[1, 2])
        self.assertEqual(t[1, 2], 8.25)

    def test_camera(self):
        x = torch.zeros(12, 38, 13, 24)
        x[..., 12:15] = 200
        x[..., 0] = 35
        alt = red79.camera(x, 0.5 + 0.25 * torch.arange(38))
        for i in (0, 6):
            torch.testing.assert_close(alt[i : i + 6], alt[i].expand(6, -1, -1, -1))
        self.assertLessEqual(float((alt[..., :3] + alt[..., 12:15]).max()), 255.00001)
        self.assertTrue(torch.isfinite(alt).all())
        patch = np.zeros((38, 13, 9, 3))
        patch[:, :, 0, 0] = 255
        obs = features(patch)
        self.assertAlmostEqual(obs[0, 0, 8], 1 / 9)

    def test_admission(self):
        rule = dict(cut=1.2)
        original = dict(onset=3, t90=3.8, at=8.0)
        v = [7.2, 1.2, 7, 0.6, 0.7, 0.3]
        q = dict(
            start=4.0,
            interrupted=False,
            regions=9,
            quality=0.9,
            clip=0,
            support=11,
            delta=0.1,
        )
        self.assertIs(accept(original, None, None, rule)[0], original)
        self.assertIsNone(accept(None, q, None, rule)[0])
        self.assertIsNone(accept(None, q, v, rule)[0])
        v[1] = 1.21
        self.assertEqual(accept(None, q, v, rule)[0]["at"], 13.90)
        self.assertIsNone(accept(None, {**q, "clip": 0.55}, v, rule)[0])
        v[5] = 0.8
        self.assertIsNone(accept(None, q, v, rule)[0])


if __name__ == "__main__":
    unittest.main()
