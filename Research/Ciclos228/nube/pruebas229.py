"""Propiedades comprobables sin pesos, nube, clips ni historial."""

import sys
import unittest
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train229 import Net, geometry, local, nuisance, paired, repair
from inferir229 import infer
from entrenar229 import assign


class Checks(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(229)
        self.x = torch.randn(8, 38, 92) * 0.12
        self.x[:, :, 17:66:4] = torch.rand(8, 38, 13)
        self.p = self.x[:, :, 14:66].unflatten(-1, (13, 4))
        self.g = self.x[:, :, 66:].unflatten(-1, (13, 2))
        self.points, self.graph = geometry()

    def test_contract(self):
        self.assertEqual(infer(torch.empty(0, 38, 92)).shape, (0, 4, 156))
        for bad in (
            torch.empty((1, 38, 93)),
            torch.zeros((3, 92)),
            torch.full((1, 38, 92), float("nan")),
        ):
            with self.assertRaises(ValueError):
                infer(bad)

    def test_graph(self):
        self.assertEqual(self.graph.shape, (13, 13))
        torch.testing.assert_close(self.graph.sum(-1), torch.ones(13))
        self.assertEqual(self.graph.diag().sum().item(), 0)
        self.assertTrue(torch.all(self.graph >= 0))
        self.assertTrue(self.graph[0, 1] > self.graph[0, 5])
        torch.testing.assert_close(self.graph[0, 1:5], self.graph[0, 1].expand(4))
        self.assertEqual(
            sorted(j for g in range(2) for i in range(2) for j in assign(g, i)),
            list(range(8)),
        )

    def test_common_spectral_change(self):
        light = torch.randn(8, 38, 1, 3) * 0.75
        moved = self.x.clone()
        moved[:, :, :14].unflatten(-1, (2, 7))[..., :3] += light
        moved[:, :, 14:66].unflatten(-1, (13, 4))[..., :3] += light
        for graph in (False, True):
            for a, b in zip(
                local(self.x, True, graph, self.graph),
                local(moved, True, graph, self.graph),
            ):
                torch.testing.assert_close(a, b, atol=3e-6, rtol=1e-5)
            m = Net(6 if graph else 2).eval()
            with torch.inference_mode():
                torch.testing.assert_close(m(self.x), m(moved), atol=1e-5, rtol=1e-5)

    def test_reference_difference_preserved(self):
        y = self.x.clone()
        y[:, :, 1] += 0.1
        y[:, :, 8] -= 0.1
        a = local(self.x, True, False)
        b = local(y, True, False)
        torch.testing.assert_close(a[2], b[2])
        self.assertTrue((b[0] - a[0]).abs().max() > 0.09)

    def test_tissue_preserved(self):
        y = self.x.clone()
        y[:, :, 15:66:4] += 0.1
        for spectral in (False, True):
            for graph in (False, True):
                a = local(self.x, spectral, graph, self.graph)[2]
                b = local(y, spectral, graph, self.graph)[2]
                torch.testing.assert_close(
                    b - a, torch.full_like(a, 0.1), atol=1e-6, rtol=1e-6
                )

    def test_occluded_location(self):
        p = torch.zeros_like(self.p)
        p[..., 3] = 1
        p[:, :, 0, 0] = 1.0
        full, _, first = repair(p, self.g, self.graph)
        p[:, :, 0, 3] = 0.0
        recovered, _, amount = repair(p, self.g, self.graph)
        self.assertTrue(torch.all(amount[:, :, 0] > first[:, :, 0]))
        self.assertTrue(torch.all(recovered[:, :, 0, 0] < full[:, :, 0, 0]))
        self.assertTrue(torch.all((amount >= 0) & (amount <= 0.95)))
        torch.testing.assert_close(p[..., 3], recovered[..., 3])
        p.zero_()
        repaired = repair(p, self.g, self.graph)
        self.assertTrue(all(torch.isfinite(a).all() for a in repaired))

    def test_pair_symmetry_and_no_mutation(self):
        for family in (1, 2, 3):
            model = Net(2 * family)
            x = self.x.repeat(4, 1, 1)
            original = x.clone()
            out = paired(x, model, torch.Generator().manual_seed(229107))
            torch.testing.assert_close(out[:8], out[8:16], rtol=0, atol=0)
            self.assertTrue(torch.any(out != x))
            self.assertTrue(torch.equal(x, original))
        fake = torch.zeros(8, 19)
        clean = nuisance(self.x, self.points, self.graph, False, False, fake)
        self.assertTrue(torch.equal(clean, self.x))

    def test_forward_backward(self):
        for family in range(4):
            x = self.x.clone().requires_grad_()
            m = Net(2 * family)
            self.assertEqual((m.spectral, m.anatomical), (family % 2 == 1, family >= 2))
            scores, conf, mean, var, near, q = m(x, aux=True, optical=True)
            self.assertEqual(tuple(scores.shape), (8, 39))
            self.assertEqual(tuple(q.shape), (8, 38, 3))
            self.assertTrue((conf[:, 0] <= conf[:, 1]).all())
            self.assertTrue(((mean > 0) & (mean < 10) & (var >= 0)).all())
            (mean.sum() + conf.sum() + q.sum() + near.sum() + scores.sum()).backward()
            self.assertTrue(x.grad.isfinite().all())
            self.assertTrue(
                all(
                    t.grad is not None and t.grad.isfinite().all()
                    for t in m.parameters()
                )
            )


if __name__ == "__main__":
    unittest.main()
