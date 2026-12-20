"""Pruebas independientes del 167. Solo datos inventados y perfiles antiguos."""

import unittest, torch, numpy as np
from unittest.mock import patch
from bancos162 import source
from anatomia163 import assess
from r164.red164 import Net
from inferir164 import infer, color
from pesos164 import load
from evidencia165 import design, decision
from reloj165 import retrospective, finish


class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.x = np.load(source("143") / "x.npy")[:6].copy()
        cls.x[:, :, :172] = 0

    def test_tissue(self):
        xy = np.tile([72.0, 110.0], (13, 1))
        xy[5, 0] += 22
        xy[9, 0] -= 22
        xy[7, 1] += 18
        xy[11, 1] -= 18
        frame = np.full((256, 144, 3), 140, np.uint8)

        def verify():
            return assess([frame] * 4, [xy] * 4)["accepted"]

        self.assertFalse(verify())
        frame[:, :33] = 35
        self.assertFalse(verify())
        frame[:, 111:] = 35
        self.assertTrue(verify())
        wide = xy.copy()
        wide[5, 0] += 100
        self.assertFalse(assess([frame] * 4, [xy] * 3 + [wide])["accepted"])

    def test_effective_horizons(self):
        r = {k: np.full((1, 4, 38), -12.0) for k in ("vote", "half", "one")}
        before = retrospective(r)
        r["half"][:, :, 20] = 12
        r["one"][:, :, 22] = 12
        after = retrospective(r)
        self.assertGreater(after[0, 0, 18], 0.7)
        np.testing.assert_array_equal(np.where((after != before)[0, 0])[0], [18])
        np.testing.assert_array_equal(after[:, :, -2:], before[:, :, -2:])

    def test_empty(self):
        self.assertEqual(
            finish(np.zeros(1, bool), None, None, None, None, None), ([None], [None])
        )

    def test_gradients(self):
        net = Net(3)
        x = torch.tensor(self.x)
        net(x)[1].mean().backward()
        self.assertTrue(
            all(
                v.grad is None
                for v in list(net.restore.parameters()) + list(net.quality.parameters())
            )
        )
        net.supervise(x[:, :, 178:], x.flip(0)[:, :, 178:], 3).backward()
        for m in (net.quality, net.restore):
            self.assertGreater(m[-1].weight.grad.abs().sum().item(), 0)

    def test_causal(self):
        nets = [Net(i).eval() for i in range(12)]
        x = self.x.copy()
        a = infer(x, nets)
        x[:, 20:, 178:] += 1
        b = infer(x, nets)
        for k, v in a.items():
            np.testing.assert_array_equal(v[:, :, :20], b[k][:, :, :20])

    def test_unchanged_gate(self):
        rng = np.random.default_rng(160)
        d = dict(
            flow=rng.normal(size=(5, 38, 4)),
            signals=rng.normal(size=(5, 38)),
            raw=rng.normal(size=(5, 9)),
        )
        r = {
            k: rng.normal(size=(5, 4, 38))
            for k in ["level", "vote", "sigma", "stable", "half", "one"]
        }
        x = design(d, r)
        for a in r.values():
            a[:, 1::2] = 1e6
        for a, b in zip(x, design(d, r)):
            np.testing.assert_array_equal(a, b)

    def test_bypass(self):
        original = self.x[:, :, 192:].reshape(6, 38, 13, 4)[:, :, :, :3]
        with patch("inferir164.load", return_value=[Net(i).eval() for i in range(12)]):
            raw, g = color(self.x, True)
            np.testing.assert_array_equal(raw, original)
            self.assertFalse(g.any())

    def test_trained(self):
        if not __import__("pesos164").folder.joinpath("Entrenamiento.json").is_file():
            self.skipTest("Antes de la GPU")
        self.assertEqual([m.family for m in load()], [i // 3 for i in range(12)])
        for k, v in infer(self.x[:2]).items():
            np.testing.assert_allclose(v, infer(self.x)[k][:2], atol=2e-5, rtol=1e-5)
        restored, g = color(self.x)
        self.assertTrue(np.all((g >= 0) & (g <= 1)))
        self.assertLessEqual(
            float(np.max(abs(restored - color(self.x, True)[0]))), 0.18001
        )


if __name__ == "__main__":
    unittest.main()
