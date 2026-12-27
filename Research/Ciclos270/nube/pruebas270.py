"""Propiedades comprobables sin pesos, nube, clips ni historial."""

import sys
import unittest
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train270 import (
    Net,
    geometry,
    local,
    nuisance,
    gaussian_score,
    shared_targets,
    optical_score,
    loss,
    paired,
    repair,
    perturb_green,
    plateau,
    teach,
    sensitivity_target,
)
from inferir270 import infer, detalle
import inferir270
from unittest.mock import patch
import numpy as np
from entrenar270 import assign


class Checks(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(258)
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
                self.assertEqual(set(initial), set(state))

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
        for i in (2, 6):
            m = Net(i).eval()
            for a, b in zip(
                local(self.x, m.faint, self.graph),
                local(moved, m.faint, self.graph),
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
        for k, shift in [(1, 0.1), (8, -0.1)]:
            offset = b[0][..., k] - a[0][..., k]
            torch.testing.assert_close(offset, torch.full_like(offset, shift))
        torch.testing.assert_close(b[-1], a[-1])

    def test_faint(self):
        params = torch.full((8, 44), 0.5)
        params[:, 0] = 0.1
        params[:, 1] = 0.0
        x = self.x
        z = nuisance(x, self.points, self.graph, True, params)
        torch.testing.assert_close(z[:, :, :14], x[:, :, :14])
        torch.testing.assert_close(z[:, :, 66:], x[:, :, 66:])
        torch.testing.assert_close(z[:, :, 17:66:4], x[:, :, 17:66:4])
        d = z[:, :, 14:66].unflatten(-1, (13, 4))[..., :3]
        mean = x[:, :, :14].unflatten(-1, (2, 7))[..., :3].mean(2, keepdim=True)
        delta = self.p[..., :3] - mean
        chroma = delta - delta.mean(-1, keepdim=True)
        torch.testing.assert_close(d - self.p[..., :3], -0.72 * chroma)
        torch.testing.assert_close(d.mean(-1), self.p[..., :3].mean(-1))

    def test_flat(self):
        x = torch.zeros_like(self.x)
        for block in local(x, True, self.graph):
            self.assertTrue(torch.isfinite(block).all())
            self.assertFalse(block.any())

    def test_dense_logscore(self):
        error = torch.randn(8, 38, dtype=torch.float64) * 0.20
        u = torch.randn_like(error) * 0.09
        diag = 0.007 + 0.15 * torch.rand_like(error)
        sigma = (diag.square() + u.square()).sqrt()
        cov = torch.diag_embed(diag.square()) + u.unsqueeze(1) * u.unsqueeze(-1)
        a = torch.linalg.solve(cov, error)
        target = ((a * error).sum(1) + torch.linalg.slogdet(cov).logabsdet) / (2 * 38)
        actual = gaussian_score(error, sigma, u)
        torch.testing.assert_close(target, actual, atol=1e-9, rtol=1e-9)
        torch.testing.assert_close(actual, gaussian_score(error, sigma, -u))

    def test_shared_sign(self):
        y = torch.zeros(8, 45)
        y[:, 5] = 1
        y[:, 0] = torch.tensor([1, 1, 1, 0] * 2)
        y[:, 1] = torch.tensor([6, 6, 6, -1] * 2)
        mean = torch.tensor([7, 7, 6, 6, 7, 5, 5, 6])
        p = torch.tensor([0.8, 0.4, 0.4, 0.6, 0.3, 0.2, 0.7, 0.8])
        bias = torch.tensor([0.03, -0.04, 0.01, 0.04, 0.04, 0.03, 0.01, 0.04])
        center = bias[:, None].expand(-1, 38)
        truth, mask = shared_targets(mean, p, center, y)
        expected = torch.tensor(
            [[1.0, 0.0, 1.0], [0.0, 1.0, 0.0], [0.0, 0.0, 0.0], [0.0, 1.0, 1.0]]
        )
        torch.testing.assert_close(truth, expected.repeat(2, 1))
        torch.testing.assert_close(mask[:, 0], y[:, 0])
        y[0, 44] = 239
        again, _ = shared_targets(mean, p, center, y)
        torch.testing.assert_close(again, truth)

    def test_masked_curves(self):
        y = torch.zeros(8, 38)
        m = Net(6).eval()
        z = m(self.x, aux=True, optical=True, diagnostics=True, uncertainty=True)
        curve, risk, u = z[-3:]
        self.assertTrue((curve[..., 1] > u.abs()).all())
        self.assertTrue(((risk >= 0) & (risk <= 1)).all())
        mask = torch.ones(8)
        mask[0] = 0
        first = optical_score(y, curve, u, mask)
        y[0] = 5
        torch.testing.assert_close(first, optical_score(y, curve, u, mask))
        self.assertEqual(float(optical_score(y, curve, u, mask * 0).detach()), 0.0)

    def test_loss_partition(self):
        y = torch.zeros(8, 45)
        y[::2, 0] = 1
        y[::2, 1] = 4
        y[3:, 5] = 1
        m = Net(2).eval()
        with torch.inference_mode():
            value = loss(m, self.x, y)
            split = sum(
                loss(m, xs, ys) * len(xs) for xs, ys in zip(self.x.split(3), y.split(3))
            ) / len(y)
            torch.testing.assert_close(value, split)

    def test_joint_interface(self):
        models = [Net(i).eval() for i in range(8)]
        with patch.object(inferir270, "network", side_effect=lambda i: models[i]):
            for x in (self.x, self.x[:0]):
                a, b, c = inferir270.juntos(x)
                np.testing.assert_array_equal(a, detalle(x))
                self.assertEqual(a.shape, (len(x), 4, 158))
                self.assertEqual(b.shape, (len(x), 4, 38, 3))
                self.assertEqual(c.shape, (len(x), 4, 3))
                np.testing.assert_allclose(a[:, :, 43:156:3], b[..., 0], atol=1e-6)
                raw = inferir270.individuales(x)[1].reshape(len(x), 4, 2, 38, 3)
                second = (raw[..., 0] ** 2 + raw[..., 1] ** 2).mean(2)
                np.testing.assert_allclose(
                    b[..., 1] ** 2 + b[..., 0] ** 2, second, atol=1e-6
                )
                np.testing.assert_allclose(b[..., 2], raw[..., 2].mean(2))

    def test_disjoint_states(self):
        for family in range(4):
            m = Net(2 * family).eval()
            q = m(self.x, aux=True, optical=True, diagnostics=True)
            cond = m(self.x, aux=True, optical=True, diagnostics=True, conditional=True)
            absent = q[0].softmax(1)[:, -1]
            halt = q[4].sigmoid()
            ready = q[-2]
            torch.testing.assert_close(halt, absent * cond[4].sigmoid())
            torch.testing.assert_close(ready, (1 - absent) * cond[-2])
            self.assertTrue((halt <= absent + 1e-6).all())
            self.assertTrue((ready + halt <= 1 + 1e-6).all())
            self.assertTrue((q[1].sigmoid()[:, 1] <= 1 - absent + 1e-6).all())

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
        m = Net(6)
        y = torch.zeros(8, 45)
        y[:, 5] = 1
        value = teach(m, self.x, self.x, y)
        self.assertTrue(m.training)
        value.backward()
        for k, t in m.named_parameters():
            self.assertEqual(
                t.grad is not None, k.startswith(("shared.", "sensitivity."))
            )
        z = torch.full((3, 39), -100.0)
        z[0, 0] = z[1, 0] = z[2, 38] = 0.0
        torch.testing.assert_close(sensitivity_target(z), torch.tensor([0.5]))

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
        for family in range(4):
            model = Net(2 * family)
            x = self.x.repeat(4, 1, 1)
            original = x.clone()
            out = paired(x, model, torch.Generator().manual_seed(258107))
            torch.testing.assert_close(out[:8], out[8:16], rtol=0, atol=0)
            self.assertTrue(torch.any(out != x))
            self.assertTrue(torch.equal(x, original))
        fake = torch.full((8, 44), 0.95)
        clean = nuisance(self.x, self.points, self.graph, False, fake)
        self.assertTrue(torch.equal(clean, self.x))

    def test_forward_backward(self):
        for family in range(4):
            x = self.x.clone().requires_grad_()
            m = Net(2 * family)
            self.assertEqual(
                (m.temporal, m.consistency), (family % 2 == 1, family >= 2)
            )
            scores, conf, mean, var, near, q, ready, sensitive, curve, risk, u = m(
                x, aux=True, optical=True, diagnostics=True, uncertainty=True
            )
            self.assertTrue((ready <= 1 - scores.softmax(-1)[:, -1] + 2e-6).all())
            self.assertEqual(tuple(scores.shape), (8, 39))
            self.assertEqual(tuple(q.shape), (8, 38, 3))
            self.assertTrue((conf[:, 0] <= conf[:, 1]).all())
            self.assertTrue(((mean > 0) & (mean < 10) & (var >= 0)).all())
            (
                ready.sum()
                + sensitive.sum()
                + risk.sum()
                + curve.sum()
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
