import unittest
import torch
import numpy as np
from red82 import Net, loss
from banco82 import HOME, expand
from entrenar82 import train, assign


class Test82(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        with np.load(HOME.parent / "r81/banco81.npz") as f:
            a, b = expand(f["entrena_x"], f["entrena_label"], 8232)
        cls.data = [torch.tensor(np.concatenate([z, z[:400]])).float() for z in (a, b)]
        cls.x, cls.y = [z[:20] for z in cls.data]

    def test_mask(self):
        m = Net(9).eval()
        end = torch.full((20,), 5.0)
        x = self.x.clone()
        x[:, 20:] = torch.rand_like(x[:, 20:]) * 255
        for a, b in zip(m(x, end), m(self.x, end)):
            self.assertTrue(torch.equal(a, b))
        self.assertTrue(torch.equal(m(x)[0][:, :17], m(self.x)[0][:, :17]))

    def test_independent(self):
        m = Net(3)
        s, g, _ = m(self.x)
        g.sum().backward()
        self.assertTrue(all(p.grad is None for p in m.timer.parameters()))
        m.zero_grad(set_to_none=True)
        s.sum().backward()
        self.assertTrue(all(p.grad is None for p in m.guard.parameters()))

    def test_pairs(self):
        for i, j in [(0, 6), (2, 7)]:
            for a in (0, 10):
                grid = 0.5 + torch.arange(38) * 0.25
                k = 1 + int((grid <= self.y[a + i, 2]).sum())
                self.assertTrue(torch.equal(self.x[a + i, :k], self.x[a + j, :k]))
        self.assertEqual(self.y[[8, 9], 1].sum(), 0)

    def test_config(self):
        self.assertEqual(
            sorted(i for g in range(2) for w in range(3) for i in assign(g, w)),
            list(range(12)),
        )
        for i in [0, 3, 6, 9]:
            _, card = train(
                i,
                dict(entrena=self.data, verifica=[z[:100] for z in self.data]),
                "cpu",
                steps=4,
            )
            self.assertEqual(card["steps"], 4)
            self.assertTrue(np.isfinite(card["history"][-1]["verification"]))


if __name__ == "__main__":
    unittest.main()
