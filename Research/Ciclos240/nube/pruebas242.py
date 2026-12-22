"""Propiedades comprobables sin pesos, nube, clips ni historial."""

import sys
import unittest
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train242 import (
    Net,
    geometry,
    local,
    nuisance,
    paired,
    repair,
    perturb_green,
    plateau,
    teach_sensitivity,
    sensitivity_target,
)
from inferir242 import infer, detalle
from entrenar242 import assign


class Checks(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(242)
        self.x = torch.randn(8, 38, 92) * 0.12
        self.x[:, :, 17:66:4] = torch.rand(8, 38, 13)
        self.p = self.x[:, :, 14:66].unflatten(-1, (13, 4))
        self.g = self.x[:, :, 66:].unflatten(-1, (13, 2))
        self.points, self.graph = geometry()

    def test_contract(self):
        self.assertEqual(infer(torch.empty(0, 38, 92)).shape, (0, 4, 156))
        self.assertEqual(detalle(torch.empty(0, 38, 92)).shape, (0, 4, 158))
        for bad in (
            torch.empty((1, 38, 93)),
            torch.zeros((3, 92)),
            torch.full((1, 38, 92), float("nan")),
        ):
            with self.assertRaises(ValueError):
                infer(bad)

    def test_common_initialization(self):
        # Agregar el módulo auxiliar después del tronco evita cambiar su inicialización.
        for seed in (2160073, 2160074):
            torch.manual_seed(seed)
            initial = Net(0).state_dict()
            for family in (1, 2, 3):
                torch.manual_seed(seed)
                state = Net(2 * family).state_dict()
                for name, expected in initial.items():
                    torch.testing.assert_close(state[name], expected, rtol=0, atol=0)
                self.assertTrue(
                    all(
                        name.startswith("parallel.")
                        for name in state.keys() - initial.keys()
                    )
                )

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
        for i in (4, 6):
            m = Net(i).eval()
            for a, b in zip(
                local(self.x, m.multiple, self.graph),
                local(moved, m.multiple, self.graph),
            ):
                torch.testing.assert_close(a, b, atol=3e-6, rtol=1e-5)
            with torch.inference_mode():
                torch.testing.assert_close(m(self.x), m(moved), atol=1e-5, rtol=1e-5)

    def test_reference_difference_preserved(self):
        y = self.x.clone()
        y[:, :, 1] += 0.1
        y[:, :, 8] -= 0.1
        a = local(self.x, True, self.graph)
        b = local(y, True, self.graph)
        torch.testing.assert_close(a[2], b[2])
        for channel, shift in [(1, -0.1), (4, 0.1), (7, 0), (10, 0)]:
            diff = b[-1][..., channel] - a[-1][..., channel]
            torch.testing.assert_close(diff, torch.full_like(diff, shift))

    def test_leak_switch(self):
        params = torch.full((8, 44), 0.5)
        params[:4, 19] = 0.1
        params[:, 20] = 0.5
        params[:, 21] = 0.02
        params[:, 36] = 0.1
        y = nuisance(self.x, self.points, self.graph, True, False, params)
        torch.testing.assert_close(y[:, :, 14:], self.x[:, :, 14:])
        d = (y - self.x)[:, :, :14].unflatten(-1, (2, 7))
        torch.testing.assert_close(
            d.sum(-1), torch.zeros(8, 38, 2), atol=1e-6, rtol=1e-6
        )
        axis = d.abs().sum(-1).argmax(2)
        self.assertTrue((axis[:4, 0] == 0).all() and (axis[:4, -1] == 1).all())
        self.assertTrue((axis[4:, 0] == 1).all() and (axis[4:, -1] == 0).all())

    def test_green_only(self):
        y = perturb_green(self.x, 0.12)
        z = perturb_green(self.x, -0.12)
        torch.testing.assert_close(y - self.x, self.x - z)
        diff = y - self.x
        self.assertTrue((diff[:, -1, 15:66:4] > 0.119).all())
        diff[:, :, 15:66:4] = 0
        self.assertFalse(diff.any())
        for multiple in (False, True):
            a = local(self.x, multiple, self.graph)[2]
            b = local(y, multiple, self.graph)[2]
            torch.testing.assert_close(
                b - a, (y - self.x)[:, :, 15:66:4], rtol=1e-5, atol=1e-6
            )

    def test_plateau(self):
        y = torch.zeros(6, 44)
        y[:, 0] = 1
        y[:, 5] = 1
        y[0, 0] = 0
        y[1, -5:] = 0.06
        y[2, -1] = 0.03
        y[3, -5:] = -0.04
        y[4, -5:] = -0.08
        y[5, 5] = 0
        ready, known = plateau(y)
        self.assertEqual(
            (ready & known).tolist(), [False, False, False, True, False, False]
        )
        self.assertFalse(known[-1])

    def test_teacher(self):
        z = torch.full((3, 39), -100.0)
        z[0, 0] = z[1, 0] = z[2, 38] = 0
        torch.testing.assert_close(sensitivity_target(z), torch.tensor([0.5]))
        m = Net(6)
        loss = teach_sensitivity(m, self.x)
        self.assertTrue(m.training)
        loss.backward()
        for key, t in m.named_parameters():
            self.assertEqual(t.grad is not None, key.startswith("sensitivity."))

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
            out = paired(x, model, torch.Generator().manual_seed(242107))
            torch.testing.assert_close(out[:8], out[8:16], rtol=0, atol=0)
            self.assertTrue(torch.any(out != x))
            self.assertTrue(torch.equal(x, original))
        fake = torch.full((8, 44), 0.95)
        clean = nuisance(self.x, self.points, self.graph, False, False, fake)
        self.assertTrue(torch.equal(clean, self.x))

    def test_forward_backward(self):
        for family in range(4):
            x = self.x.clone().requires_grad_()
            m = Net(2 * family)
            self.assertEqual((m.green, m.multiple), (family % 2 == 1, family >= 2))
            scores, conf, mean, var, near, q, ready, sensitive = m(
                x, aux=True, optical=True, diagnostics=True
            )
            self.assertTrue((ready <= 1 - scores.softmax(-1)[:, -1] + 2e-6).all())
            self.assertEqual(tuple(scores.shape), (8, 39))
            self.assertEqual(tuple(q.shape), (8, 38, 3))
            self.assertTrue((conf[:, 0] <= conf[:, 1]).all())
            self.assertTrue(((mean > 0) & (mean < 10) & (var >= 0)).all())
            (
                ready.sum()
                + sensitive.sum()
                + mean.sum()
                + conf.sum()
                + q.sum()
                + near.sum()
                + scores.sum()
            ).backward()
            self.assertTrue(x.grad.isfinite().all())
            self.assertTrue(
                all(
                    t.grad is not None and t.grad.isfinite().all()
                    for t in m.parameters()
                )
            )


if __name__ == "__main__":
    unittest.main()
