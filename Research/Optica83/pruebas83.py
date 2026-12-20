"""Pruebas de contratos con tensores ficticios, sin acceso al examen."""

import unittest
import numpy as np
import torch
from red83 import Net, loss
from entrenar83 import assign
from rasgos83 import END, features, curves, seq
from inferir83 import predict
from politica83 import early, decide


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(181)
        cls.models = [Net(i).eval() for i in range(12)]
        cls.x = np.random.default_rng(83).uniform(15, 215, (10, 39, 15, 4)).astype("f")
        cls.x[..., 3] /= 215
        cls.out = predict(cls.models, cls.x)

    def test_all_assignments(self):
        self.assertEqual(
            sorted(k for g in range(2) for w in range(3) for k in assign(g, w)),
            list(range(12)),
        )

    def test_suffix(self):
        for k in [1, 17, 34]:
            y = self.x.copy()
            y[:, k + 1 :] = 255 - y[:, k + 1 :]
            pred = predict(self.models, y)
            np.testing.assert_array_equal(pred[:, :, :k], self.out[:, :, :k])
            for a, b in zip(seq(pred), seq(self.out)):
                np.testing.assert_array_equal(a[:, :k], b[:, :k])

    def test_permutation(self):
        p = np.arange(9, -1, -1)
        out = predict(self.models, self.x[p])
        np.testing.assert_allclose(out, self.out[p], atol=1e-6)
        self.assertEqual(curves(out)[4].shape, (10, 6, 38))
        self.assertTrue(np.isfinite(features(self.x, np.zeros((10, 21)), out)[0]).all())

    def test_training(self):
        label = torch.zeros(10, 41)
        label[:, 0] = 1
        label[[0, 2, 6, 7], 1] = 1
        label[[0, 2, 6, 7], 2] = 5
        label[5, 0] = 0
        for i in (0, 3, 6, 9):
            net = Net(i).train()
            a = loss(net, torch.tensor(self.x), label)
            a.backward()
            self.assertTrue(torch.isfinite(a))
            for w in net.parameters():
                if w.grad is not None:
                    self.assertTrue(torch.isfinite(w.grad).all())

    def test_first_only(self):
        r = dict(sequential=0, threshold=1.2)
        z = np.zeros_like(self.out)
        z[..., 5] = 0.25
        z[..., 8] = -12
        for j in (7, 27):
            z[:, :, j, 1] = 10
            z[:, :, j, 8] = 12
        t, a = early(z, r)
        np.testing.assert_array_equal(a, np.full(len(t), END[7]))
        np.testing.assert_array_equal(t, a - 0.25)
        z[:, :, :, 1] = -20
        self.assertTrue((early(z, r)[0] == -1).all())

    def test_rivals(self):
        y = self.out.copy()
        y[:, :, :, 3:5] = 25
        y[:, :, :, 8] = 50
        self.assertTrue((early(y, dict(sequential=0, threshold=0.1))[1] < 0).all())

    def test_retrospective(self):
        p = dict(veto=True, blend=0.5, cut=3, route=0, clock=0)
        q = ([3], [6], True, False)
        self.assertIsNone(decide(None, 2, q, p)[0])
        q = ([4], [6], True, False)
        self.assertEqual(decide(None, 2, q, p)[0]["at"], 11.9)
        self.assertIsNone(decide(None, 2, None, p)[0])
        base = dict(t90=6.6, onset=2, at=11)
        self.assertEqual(decide(base, 2, q, p)[0]["t90"], 6.35)
        self.assertIsNone(decide(base, 2, (*q[:3], True), p)[0])


if __name__ == "__main__":
    unittest.main()
