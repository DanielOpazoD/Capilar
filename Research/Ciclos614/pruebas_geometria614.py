"""Contratos de geometría y de separación óptica en campos analíticos."""

import unittest

import torch

from geometria614 import WIDTH, describe

CORE = [
    (x / 3, y / 3) for y in range(-2, 3) for x in range(-2, 3) if x * x + y * y <= 4
]
RING = [
    (x / 162, y / 162)
    for x, y in (
        (0, -162),
        (115, -115),
        (162, 0),
        (115, 115),
        (0, 162),
        (-115, 115),
        (-162, 0),
        (-115, -115),
    )
]
X, Y = torch.tensor(CORE + RING).T


def dark(n=1):
    return torch.zeros(n, 121, 21, 3), torch.zeros(n, 121, 21), torch.zeros(n, 121, 2)


def noisy():
    rng = torch.Generator().manual_seed(614)
    return [torch.randn(a.shape, generator=rng) * 0.04 for a in dark(4)]


def equal(x, y, tol=1.0e-5):
    torch.testing.assert_close(x, y, atol=tol, rtol=tol)


class Geometry(unittest.TestCase):
    def test_size_and_gradients(self):
        inputs = [x.requires_grad_() for x in noisy()]
        f = describe(*inputs)
        self.assertEqual(f.shape, (4, 101, WIDTH))
        self.assertEqual(f.dtype, torch.float32)
        self.assertTrue(torch.isfinite(f).all() and f.abs().max() <= 8)
        f.square().mean().backward()
        for x in inputs:
            self.assertTrue(torch.isfinite(x.grad).all())
            self.assertGreater(x.grad.abs().max().item(), 0)
        with self.assertRaises(ValueError):
            describe(inputs[0][:, 20:], inputs[1], inputs[2])
        with self.assertRaises(ValueError):
            describe(inputs[0], inputs[1][:, :, :13], inputs[2])

    def test_independent(self):
        x = noisy()
        batch = describe(*x)
        equal(batch[:1], describe(*[v[:1] for v in x]))
        equal(batch.flip(0), describe(*[v.flip(0) for v in x]))
        equal(batch, describe(*[v + v[:, :1] for v in x]))
        with torch.autocast("cpu", dtype=torch.bfloat16):
            equal(batch, describe(*x))

    def test_plane_and_harmonics(self):
        z, q, p = dark()
        z[:, 20:, :, 2] = (
            0.2
            + 0.14 * X
            - 0.1 * Y
            + 0.05 * (X.square() - Y.square())
            - 0.07 * (2 * X * Y)
        )
        q[:, 20:] = 0.02 + 0.05 * X + 0.18 * Y
        f = describe(z, q, p)
        equal(f[:, :, :24], torch.zeros_like(f[:, :, :24]))
        equal(f[0, 50, 26:44:4], torch.tensor([0.2, 0.14, -0.1, 0.05, -0.07]) * 3)
        equal(
            f[0, 0, 80:84],
            torch.tensor([0.14 * 0.05 - 0.1 * 0.18, 0.14 * 0.18 + 0.1 * 0.05, 0.0, 0.0])
            * 25,
        )

    def test_radial_shape(self):
        z, q, p = dark()
        radial = X[:13].square() + Y[:13].square()
        z[:, 20:, :13, 0] = radial - radial.mean()
        f = describe(z, q, p)
        self.assertGreater(f[0, 0, 20].item(), 0.1)
        equal(f[0, 0, :20], torch.zeros(20))

    def test_amplitude_only(self):
        z, q, p = dark()
        d = torch.linspace(1, 0, 101)
        h = (1 + 0.1 * X[:13] + 0.07 * Y[:13] ** 2).unsqueeze(-1) * torch.tensor(
            [-0.5, 0.1, 0.72]
        )
        z[:, 20:, :13] = d[:, None, None] * h
        f = describe(z, q, p)
        equal(f[0, :, 77], d)
        equal(f[0, 0, 68:72], torch.zeros(4))
        equal(f[0, :, 44:68], torch.zeros(101, 24))
        equal(f[0, :, 84:], torch.zeros(101, 12))

    def test_lag_then_shadow(self):
        z, q, p = dark()
        d = torch.linspace(1, 0, 101)
        z[:, 20:, :13, 2] = d[:, None] + 0.3 * X[:13] * d[:, None] * (1 - d[:, None])
        f = describe(z, q, p)
        self.assertGreater(f[0, 50, 50].item(), 0.2)
        equal(f[0, :, 84:], torch.zeros(101, 12))
        # Perturbación cromática tardía que mantiene la proyección global.
        z[:, 100:, :13, 0] = 0.04 * X[:13]
        shifted = describe(z, q, p)
        equal(shifted[0, :, 77], d)
        equal(shifted[0, :80, 84:], torch.zeros(80, 12))
        equal(shifted[0, 80:, 87], torch.full((21,), 0.48))

    def test_gyro(self):
        z, q, p = dark(3)
        p[0].fill_(float("nan"))
        p[1, 21:, 1] = 0.1
        p[1, 24, 0] = float("nan")
        p[1, 25:, 1] = 0.24
        p[2, :20, :] = float("nan")
        f = describe(z, q, p)
        self.assertTrue(torch.isfinite(f).all())
        equal(f[[0, 2], :, 72:77], torch.zeros(2, 101, 5))
        equal(f[1, 1, 72:77], torch.tensor([0.0, 0.3, 0.0, 1.2, 1.0]))
        equal(f[1, 4, 72:77], torch.zeros(5))
        equal(f[1, 5, 72:77], torch.tensor([0.0, 0.72, 0.0, 0.0, 1.0]))

    @unittest.skipUnless(torch.backends.mps.is_available(), "Requiere Metal")
    def test_mps(self):
        x = noisy()
        equal(describe(*x), describe(*[a.to("mps") for a in x]).cpu(), tol=0.0001)


if __name__ == "__main__":
    unittest.main()
