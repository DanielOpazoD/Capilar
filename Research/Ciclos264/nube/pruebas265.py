"""Propiedades comprobables sin pesos, nube, clips ni historial."""

import sys
import unittest
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train265 import (
    Net,
    geometry,
    local,
    nuisance,
    motion,
    transport,
    common_prefix,
    late_light,
    judge_loss,
    paired,
    repair,
    perturb_green,
    plateau,
    teach_sensitivity,
    sensitivity_target,
)
from inferir265 import infer, detalle
import inferir265
from unittest.mock import patch
import numpy as np
from entrenar265 import assign


class Checks(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(265)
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
                torch.testing.assert_close(
                    m(self.x, foundation=True),
                    m(moved, foundation=True),
                    atol=1e-5,
                    rtol=1e-5,
                )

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

    def test_motion_twins(self):
        x = self.x.repeat(2, 1, 1)
        original = x.clone()
        moved = motion(x, self.points, torch.Generator().manual_seed(265151))
        self.assertTrue(torch.equal(x, original))
        self.assertTrue(torch.equal(moved[:8], moved[8:]))
        self.assertTrue(torch.equal(moved[:, :, :14], x[:, :, :14]))
        self.assertTrue(torch.equal(moved[:, 0], x[:, 0]))
        self.assertTrue((moved != x).any())
        self.assertTrue(
            ((moved[:, :, 17:66:4] >= 0) & (moved[:, :, 17:66:4] <= 1)).all()
        )

    def test_transport(self):
        x = self.x
        zero = torch.zeros(len(x), 38, 13, 2)
        torch.testing.assert_close(transport(x, self.points, zero), x, rtol=0, atol=0)
        zero[:, :, 0, 0] = 0.78
        moved = transport(x, self.points, zero)
        for k in (slice(None, 14), slice(18, 66), slice(68, None)):
            self.assertTrue(torch.equal(moved[:, :, k], x[:, :, k]))
        self.assertFalse(torch.equal(moved[:, :, 14:18], x[:, :, 14:18]))
        self.assertFalse(torch.equal(moved[:, :, 66:68], x[:, :, 66:68]))

    def test_prefix(self):
        z = self.x.repeat(2, 1, 1)
        y = torch.zeros(16, 44)
        y[:8, 0] = 1
        y[:8, 2] = torch.arange(8) + 8
        y[8:, 4] = 1
        y[:, 5] = 1
        y[8:, -1] = 0.11
        z[8:, 22:, 15] += 0.10
        # Seis controles negativos del criterio y dos bordes incluidos.
        z[8, 19, 15] += 0.001
        z[9] = z[1]
        y[10, 12] += 0.001
        y[11, -1] = 0.10001
        y[12, -1] = 0.12001
        y[13, 5] = 0
        y[14, -1] = 0.1001
        y[15, -1] = 0.12
        self.assertEqual(common_prefix(z, y, torch.arange(8)).tolist(), [6, 7])

    def test_artifact_prefix(self):
        params = torch.rand(8, 16)
        params[:, 8] = 0.2
        x = self.x.repeat(2, 1, 1)
        original = x.clone()
        changed = late_light(x, self.points, params.repeat(2, 1))
        self.assertTrue(torch.equal(x, original))
        self.assertTrue(torch.equal(x[:, :20], changed[:, :20]))
        self.assertTrue(torch.equal(changed[:8], changed[8:]))
        self.assertTrue(torch.all((changed[:, 20:] != x[:, 20:]).flatten(1).any(1)))
        self.assertTrue(torch.equal(x[:, :, 17:66:4], changed[:, :, 17:66:4]))
        self.assertTrue(torch.equal(x[:, :, 66:], changed[:, :, 66:]))

    def test_independent_gradients(self):
        m = Net(6)
        y = torch.zeros(8, 44)
        y[::2, 0] = 1
        y[1::4, 4] = 1
        z = self.x.clone().requires_grad_()
        judge_loss(m.verifier, z, y, 2).backward()
        for key, w in m.named_parameters():
            self.assertEqual(w.grad is not None, key.startswith("verifier."))
        self.assertEqual(z.grad[:, :16].abs().max().item(), 0)
        self.assertGreater(z.grad[:, 16:].abs().max().item(), 0)

    def test_separate_sensors(self):
        m = Net(6).eval()
        aux = dict(aux=True, optical=True, diagnostics=True)
        original = m(self.x, foundation=True, **aux)
        combined = m(self.x, with_late=True, **aux)
        judge = m.verifier(self.x)
        torch.testing.assert_close(judge.softmax(1), combined[-1])
        gate = lambda f: f[0][:, :38].logsumexp(1) - f[0][:, 38]
        expected = 0.75 * gate(original) + 0.25 * (
            judge[:, 0] - judge[:, 1:].logsumexp(1)
        )
        torch.testing.assert_close(gate(combined), expected)
        torch.testing.assert_close(
            original[0][:, :38].softmax(1), combined[0][:, :38].softmax(1)
        )
        torch.testing.assert_close(original[2], combined[2])
        torch.testing.assert_close(original[5], combined[5])

    def test_joint_interface(self):
        models = [Net(i).eval() for i in range(8)]
        with patch.object(inferir265, "network", side_effect=lambda i: models[i]):
            for x in (self.x, self.x[:0]):
                a, b = inferir265.juntos(x)
                np.testing.assert_array_equal(a, detalle(x))
                np.testing.assert_array_equal(b, inferir265.tardio(x))
                self.assertEqual(a.shape, (len(x), 4, 158))
                self.assertEqual(inferir265.base(x).shape, (len(x), 4, 158))
                self.assertEqual(b.shape, (len(x), 4, 3))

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
        for family in range(4):
            model = Net(2 * family)
            x = self.x.repeat(4, 1, 1)
            original = x.clone()
            out = paired(x, model, torch.Generator().manual_seed(265107))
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
            self.assertEqual((m.hard, m.artifacts), (family % 2 == 1, family >= 2))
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
