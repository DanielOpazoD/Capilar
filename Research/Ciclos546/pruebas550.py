import unittest
import numpy as np
import torch
from canales547 import maps, quality
from contacto546 import data, load, estimate, GROUPS
from train550 import features, Model, derivatives, permutation, train
from ondas549 import wave


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.x, cls.raw, cls.d, _ = data(GROUPS["entrena"][0])
        cls.models = load()
        cls.p = estimate(cls.models, cls.x, cls.raw, cls.d)

    def test_fixed_anchor(self):
        raw = self.raw.copy()
        raw[:, 12:] = 0
        np.testing.assert_equal(self.p, estimate(self.models, self.x, raw, self.d))

    def test_prefixes(self):
        m = Model().eval()
        x = self.x.copy()
        raw = self.raw.copy()
        x[:, 32:] = raw[:, 32:, :, :].mean() * 1.4
        raw[:, 32:] = 12
        a, b = (
            torch.tensor(maps(v, u, self.p)) for v, u in [(x, raw), (self.x, self.raw)]
        )
        with torch.no_grad():
            for arm in range(4):
                mix = permutation(len(a), 172, "cpu")
                u, v = features(a, arm, mix), features(b, arm, mix)
                self.assertTrue(torch.equal(u[:, :14], v[:, :14]))
                torch.testing.assert_close(m(u)[:, :14], m(v)[:, :14])

    def test_light_and_saturation(self):
        self.assertEqual(quality(np.array([125, 175, 255])).tolist(), [1, 1, 0])
        x = np.zeros_like(self.x)
        raw = np.zeros_like(self.raw)
        gain = np.linspace(0.75, 1.0, 85, dtype="f")
        raw[:, :, :, :3] = gain[None, :, None, None] * 110
        x[:, :85, 75:99] = gain[None, :, None] * 100
        x[:, :, 140] = 1
        a = maps(x, raw, self.p)[:, :, :441].reshape(9, 31, 49, 9)
        self.assertLess(abs(a[:, :, :, :3]).max(), 0.0001)

    def test_motion(self):
        q = torch.ones((1, 31, 7, 7))
        self.assertEqual(float(derivatives(q, q).abs().max()), 0.0)
        c = (
            torch.arange(7)[None, None, None, :]
            - 0.15 * torch.arange(31)[None, :, None, None]
        )
        a = derivatives(c * q, q)
        self.assertTrue((a[:, 8:, :, :, 4] > 0).all())
        self.assertLess(a[:, 8:, :, :, 5].abs().max().item(), 1e-6)
        self.assertLess(a[:, 8:, :, :, 1].abs().max().item(), 1e-4)

    def test_waves(self):
        w = np.arange(1, 14, dtype=float)
        w /= w.sum()
        for cap in [0.89, 0.895, 0.905, 0.91, 1.0]:
            l = np.linspace(0, cap, 121)
            u = wave(l, np.arange(13), w)
            np.testing.assert_allclose(u @ w, l, atol=1e-10)
            self.assertGreaterEqual(np.diff(u, axis=0).min(), -1e-8)
            self.assertEqual((u @ w >= 0.90).any(), cap >= 0.90)

    def test_train(self):
        x = torch.tensor(maps(self.x, self.raw, self.p))
        y = torch.zeros(len(x), 95)
        y[:6, 0] = 1
        y[:3, 1] = 1.4
        y[:3, 50:64] = 1
        for i in range(0, 16, 4):
            _, card = train(i, dict(entrena=[x, y], verifica=[x, y]), "cpu", 2, 8, 30)
            self.assertTrue(np.isfinite(card["score"]))


if __name__ == "__main__":
    unittest.main()
