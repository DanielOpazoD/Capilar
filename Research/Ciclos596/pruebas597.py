import unittest

import numpy as np
import torch
import train591

import train597 as student
from banco596 import BLOCKS, WORK
from preparar597 import quantize, weights

torch.set_num_threads(1)


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with np.load(WORK / "verifica.npz") as f:
            cls.x = torch.from_numpy(f["x"][:16])
            y = f["prior"][:16]
        t = np.load(WORK / "verifica_588b.npy")[:16]
        cls.b = torch.tensor(np.c_[y, t], dtype=torch.float32)
        cls.weights = torch.from_numpy(weights())

    def test_init(self):
        net = train591.Model(2)
        student.restore(net, self.weights[0])
        net.eval()
        old = train591.features(self.x[:, :, :24], 2)
        for arm in range(4):
            p = student.Model(arm)
            student.restore(p, self.weights[0])
            f = student.features(self.x, arm)
            self.assertTrue(torch.equal(f[:, :, :59], old))
            torch.testing.assert_close(
                p.eval()(f)[0], net(old)[0], rtol=0.0001, atol=0.00005
            )

    def test_sharing(self):
        t = student.Model(0).eval()(student.features(self.x, 0))
        f = self.b.clone()
        f[:, 103:] = 0
        self.assertTrue(
            torch.equal(student.loss(t, self.b[:, :103]), student.loss(t, f[:, :103]))
        )
        self.assertFalse(
            torch.equal(student.distillation(t, self.b), student.distillation(t, f))
        )
        x = self.x.clone()
        x[:, :, 20:] = 999.0
        self.assertTrue(
            torch.equal(student.features(self.x, 0), student.features(x, 1))
        )
        self.assertFalse(
            torch.equal(student.features(self.x, 2), student.features(x, 3))
        )

    def test_minimo(self):
        data = {
            "initial": self.weights,
            "entrena": (self.x, self.b),
            "verifica": (self.x, self.b),
        }
        for arm in range(4):
            _, report = student.train(4 * arm, data, "cpu", 2, 8, 1.0)
            self.assertTrue(np.isfinite(report["best"]))

    def test_quant(self):
        a = self.x.numpy()
        np.testing.assert_allclose(np.cumsum(quantize(a), 1) / 2000.0, a, atol=0.000251)

    def test_aislamiento(self):
        ids = [(s + i) for s, n in BLOCKS.values() for i in range(n)]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
