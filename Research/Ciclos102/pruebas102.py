"""Pruebas unitarias sintéticas y verificaciones de invariancia de las redes."""

from importlib import import_module
import unittest
import numpy as np
import torch
from campo102 import ROOT
from auditar102 import causal
from motor102 import predict
from evidencia102 import choose, admit, aligned, AXIS, features
from motor import Input


def sample():
    rng = np.random.default_rng(102)
    x = rng.normal(size=(8, 38, 178)).astype("f")
    return Input(
        x,
        rng.normal(size=(8, 21)),
        x[:, :, 96:133],
        np.full(8, 2.3),
        [None] * 8,
        [None] * 8,
    )


class Synthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(99)
        cls.a = sample()
        cls.nets = [import_module("r102.red102").Net(i).eval() for i in range(12)]
        cls.out = predict(cls.nets, cls.a.x)

    def test_no_hidden_suffix(self):
        self.assertLess(max(causal(self.nets, self.a.x)), 1e-4)

    def test_retro_channels_ignored(self):
        alt = self.a.x.copy()
        alt[:, :, 96:133] = 12345
        for a, b in zip(self.out, predict(self.nets, alt), strict=True):
            np.testing.assert_array_equal(a, b)

    def test_time_alignment(self):
        np.testing.assert_array_equal(
            aligned(np.tile(AXIS, (5, 1)), np.array([0.5, 4.5, 8.71, 9.55, 9.75])),
            [0.75, 4.75, 8.75, 9.75, 9.75],
        )

    def test_future_unsupported(self):
        out = [v.copy() for v in self.out]
        out[0] = np.full_like(out[0], -7.0)
        out[0][:, :, -1] = 9
        out[3][:] = 4.0
        out[5][:] = -100
        out[5][:, :, 14] = 100
        from r102.regla import evidence

        self.assertFalse(evidence(self.a, out)[-1].any())

    def test_same_features_when_batched(self):
        full = features(self.a, self.out)
        a = self.a.subset(np.arange(8) < 2)
        part = features(a, predict(self.nets, a.x))
        for k in ("median", "safe", "curve", "tail", "stable"):
            np.testing.assert_allclose(full[k][:2], part[k], atol=2e-5)

    def test_controls_and_premature_set_floor(self):
        ev = (
            np.array([[5], [9], [11], [10]]),
            np.array([[4], [8], [7], [5.9]]),
            np.ones(4, bool),
        )
        t = np.array([-1, 9.48, 7.0, 6.0])
        old = np.full(4, -1.0)
        p, r = choose(ev, old, t, np.array([0, 0.5, 0, 0]))
        self.assertGreater(p["cut"], 9)
        np.testing.assert_array_equal(admit(ev, old, p), [-1, -1, 7.0, 5.9])

    def test_no_overwrite(self):
        ev = np.ones((2, 1)), np.ones((2, 1)) * 4, np.ones(2, bool)
        np.testing.assert_array_equal(
            admit(ev, np.array([3.0, -1.0]), dict(clock=0, route=0, cut=0.2)), [3, 4]
        )

    def test_available_architectures(self):
        for k in range(102, 107):
            if not (ROOT / f"r{k}/red{k}.py").is_file():
                continue
            nets = [
                import_module(f"r{k}.red{k}").Net(i).eval() for i in range(0, 12, 3)
            ]
            self.assertLess(max(causal(nets, self.a.x)), 1e-4)


if __name__ == "__main__":
    unittest.main()
