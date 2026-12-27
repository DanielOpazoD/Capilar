"""Pruebas que se ejecutan antes del entrenamiento y sin abrir las etiquetas de examen."""

import json
import unittest

import numpy as np
import torch

import camara558 as cam
import train562 as net
from optica559 import ambient, labels, load


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(562)
        cls.s = 31065001
        cls.z, cls.a, cls.m = load(cls.s)

    def test_partition(self):
        ids = sum(cam.GROUPS.values(), [])
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(
            [len(k) for k in cam.GROUPS.values()], [232, 48, 152, 40, 40, 24]
        )
        self.assertRaises(AssertionError, labels, 31101001, self.z, self.m)

    def test_reference(self):
        f = np.load(cam.WORK / f"fondo/{self.s}.npy")
        u, w, _ = ambient(f)
        self.assertTrue((w > 0.1).any())
        first = f.copy()
        first[:, :, 6:] = 0.0
        self.assertFalse(ambient(first)[1].any())
        # Alterar el pulpejo no puede cambiar el cálculo del fondo a centro fijo.
        pre = cam.times(self.s)[0]
        r = json.loads((cam.bank(self.s) / f"meta/{self.s}.json").read_text())[0]
        movie = cam.prev.frames(
            cam.bank(self.s) / "clips" / (r["key"] + ".mp4"),
            round((r["start"] - pre) * 30),
            round((pre + 6) * 30) + 1,
        )
        x, b, d, p, m, tiles = cam.extract(movie)
        np.testing.assert_allclose(tiles[1:27], f[0, 1:27], atol=1e-6)
        y, xgrid = np.indices(movie[1].shape[1:3])
        mid = np.array(m["center"]) * [108, 192]
        movie[1][:, np.hypot(y - mid[1], xgrid - mid[0]) < m["rad"] * 108] = 255
        np.testing.assert_array_equal(tiles, cam.tiles(movie, m))
        # La rejilla completa conserva las mismas medidas que la decodificación truncada.
        with np.load(cam.store(self.s)) as g:
            np.testing.assert_allclose(x[:84], g["x"][0, :84], atol=1e-5)

    def test_invariant(self):
        u = torch.tensor(self.z)
        v = u.clone()
        v[:, :, 39:42] = 2.8
        v[:, :, 47] = 0.7
        torch.testing.assert_close(
            net.features(u, 1), net.features(v, 1), rtol=0, atol=0
        )
        v = u.clone()
        v[:, :, 42:47] = 0.1
        torch.testing.assert_close(
            net.features(u, 0), net.features(v, 0), rtol=0, atol=0
        )

    def test_training(self):
        x = torch.tensor(self.z[:8])
        y = torch.tensor(labels(self.s, self.z, self.m)[:8])
        self.assertEqual(y.shape[1], net.L)
        for i in range(4):
            model = net.Model().eval()
            z, t = net.warp(x, y, i, torch.linspace(0.65, 1.35, len(y)))
            a = net.features(z, i)
            v = model(a)
            b = z.clone()
            b[:, 22:] = torch.randn_like(b[:, 22:])
            torch.testing.assert_close(
                v[:, :22], model(net.features(b, i))[:, :22], atol=0, rtol=0
            )
            loss = net.loss(v, a, t, i, True)
            loss.backward()
            self.assertTrue(
                all(torch.isfinite(p.grad).all() for p in model.parameters())
            )

    def test_real_batch(self):
        ids = [31065002, 31065003, 31065009, 31065001]
        rows = [load(s) for s in ids]
        x = torch.tensor(np.concatenate([z for z, _, m in rows]))
        y = torch.tensor(
            np.concatenate([labels(s, z, m) for s, (z, _, m) in zip(ids, rows)])
        )
        for index in [0, 12]:
            p, c = net.train(
                index, {"entrena": (x, y), "verifica": (x, y)}, "cpu", 3, 18, 15
            )
            self.assertTrue(np.isfinite(c["best"]) and len(p) > 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
