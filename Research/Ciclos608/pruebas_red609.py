"""Contrato observacional, geometría y estabilidad de la red 609."""

import unittest

import torch

from red609 import Restorer


class RestorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        threads = torch.get_num_threads()
        cls.addClassCleanup(torch.set_num_threads, threads)
        torch.set_num_threads(min(threads, 3))

    def setUp(self):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(609)
            self.net = Restorer().eval()
            self.z = torch.randn(3, 121, 21, 3) * 0.12
            self.q = torch.randn(3, 121, 21) * 0.05
            self.p = torch.randn(3, 121, 2) * 0.07

    @torch.no_grad()
    def test_aislamiento(self):
        total = self.net(self.z, self.q, self.p)
        one = self.net(self.z[1:2], self.q[1:2], self.p[1:2])
        for whole, single in zip(total, one, strict=True):
            torch.testing.assert_close(whole[1:2], single, rtol=1e-5, atol=2e-6)

    @torch.no_grad()
    def test_ocultacion(self):
        mask = torch.ones_like(self.q, dtype=torch.bool)
        mask[:, :, 0] = False
        mask[1, :, 14] = False
        mask[2, :20, 1] = False
        mask[:, 45:51] = False
        z1 = torch.where(mask.unsqueeze(-1), self.z, 100.0)
        q1 = torch.where(mask, self.q, -100.0)
        z2 = torch.where(mask.unsqueeze(-1), self.z, torch.nan)
        q2 = torch.where(mask, self.q, torch.nan)
        self.p[0].fill_(torch.nan)
        first = self.net(z1, q1, self.p, mask)
        second = self.net(z2, q2, self.p)
        for a, b in zip(first, second, strict=True):
            torch.testing.assert_close(a, b, atol=0, rtol=0)

    @torch.no_grad()
    def test_calibracion_en_reposo_por_zona(self):
        x = self.net(self.z, self.q, self.p)
        y = self.net(
            self.z + self.z[:, :1], self.q + self.q[:, :1], self.p + self.p[:, :1]
        )
        for a, b in zip(x, y, strict=True):
            torch.testing.assert_close(a, b, atol=1e-5, rtol=1e-5)

    @torch.no_grad()
    def test_campo_afin_del_anillo(self):
        # Un plano de luz que varía en el tiempo debe cancelarse. Una
        # perturbación circunscrita a una zona debe conservar esa localización.
        u = 115 / 162
        ring = torch.tensor(
            [(0, -1), (u, -u), (1, 0), (u, u), (0, 1), (-u, u), (-1, 0), (-u, -u)]
        )
        xy = torch.cat((self.net.xy, ring))
        field = (xy[:, 0] - 1.2 * xy[:, 1] + 0.8)[None, :, None]
        z = (
            torch.linspace(0, 1, 121)[:, None, None]
            * field
            * torch.tensor([-0.8, 0.1, 1.0])
        )
        z = z[None].repeat(2, 1, 1, 1)
        z[1, 20:, 6, 0] -= 0.4
        x = self.net._observe(z, self.q[:2] * 0, self.p[:2], None)[0]
        expected = torch.zeros_like(x)
        expected[1, 20:, 6, 0] = -0.4
        torch.testing.assert_close(x, expected, atol=2e-6, rtol=0)

    @torch.no_grad()
    def test_pausa_y_retroceso_permitidos(self):
        # Aíslamos el prior de la red. La fase puede aumentar, detenerse,
        # disminuir y reanudarse cuando la propia señal lo indica.
        for p in self.net.parameters():
            p.zero_()
        z = torch.zeros_like(self.z)
        z[:, 20:40, :13, 0] = -1.0
        z[:, 40:60, :13, 0] = -0.1
        z[:, 60:70, :13, 0] = -0.6
        z[:, 70:, :13, 0] = -0.05
        path = self.net(z, self.q, self.p)[1]
        torch.testing.assert_close(
            path[0, [0, 20, 30, 40, 50]], torch.tensor([0.025, 0.90, 0.90, 0.40, 0.95])
        )

    def test_formas(self):
        for inp in (
            (self.z[:, :101], self.q, self.p),
            (self.z, self.q[:, :, :13], self.p),
            (self.z, self.q, self.p[:1]),
            (self.z, self.q, self.p, self.q[:, :101]),
        ):
            with self.assertRaises(ValueError):
                self.net(*inp)

    def test_autocast_cpu_bfloat16(self):
        # Ejercicio de las rutas mixtas con entradas FP32, como en el
        # entrenador. La compatibilidad del dispositivo CUDA se mide aparte.
        if not torch.amp.autocast_mode.is_autocast_available("cpu"):
            self.skipTest("Se requiere autocast en CPU")
        with torch.autocast("cpu", dtype=torch.bfloat16):
            out = self.net(self.z, self.q, self.p)
        self.assertEqual(out[2].dtype, torch.bfloat16)
        value = sum(x.float().square().mean() for x in out)
        self.assertTrue(value.isfinite())
        value.backward()
        self.assertTrue(all(p.grad.isfinite().all() for p in self.net.parameters()))

    def test_salida_y_gradiente(self):
        devices = ["cpu"]
        if torch.cuda.is_available():
            devices.append("cuda")
        for device in devices:
            net = self.net.to(device)
            p = self.p.clone()
            p[2].fill_(torch.nan)
            z = self.z.clone()
            z[2].fill_(0)
            with torch.autocast(
                "cuda",
                dtype=torch.bfloat16,
                enabled=device == "cuda" and torch.cuda.is_bf16_supported(),
            ):
                out = net(z.to(device), self.q.to(device), p.to(device))
                clean, path, logits, clock = out
                self.assertEqual(clean.shape, (3, 101, 13, 3))
                self.assertEqual(path.shape, (3, 101))
                self.assertEqual(logits.shape, (3, 3))
                self.assertEqual(clock.shape, (3,))
                self.assertTrue(((path >= 0) & (path <= 1)).all())
                self.assertTrue(((clock >= 0) & (clock <= 9)).all())
                loss = sum(a.square().mean() for a in out)
            self.assertTrue(loss.isfinite())
            loss.backward()
            for name, param in net.named_parameters():
                with self.subTest(device=device, parameter=name):
                    self.assertIsNotNone(param.grad)
                    self.assertTrue(param.grad.isfinite().all())


if __name__ == "__main__":
    unittest.main()
