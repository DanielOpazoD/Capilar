"""Pruebas previas. Se comprueban causalidad, ejes temporales y recuperación individual."""

import json
import unittest

import numpy as np
import torch

from campos552 import SETS, bank, frames, track
from fisica554 import check, profile
from matrices552 import labels, original, prepared, read, times
from nivel552 import F, N, T, trace, truncate
from train556 import Model, cost, features


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        torch.manual_seed(552)
        cls.s = 31074001
        cls.z, cls.a, cls.m = prepared(cls.s)

    def test_bancos(self):
        allhands = sum(SETS.values(), [])
        self.assertEqual(len(allhands), len(set(allhands)))
        self.assertEqual(len(SETS["entrena"]), 264)
        self.assertEqual(len(SETS["verifica"]), 32)
        self.assertEqual(len(SETS["ajuste"]), 280)
        self.assertEqual(F, 93)
        self.assertEqual(N, 67)
        self.assertTrue(np.all(np.diff(T) > 0))

    def test_futuro(self):
        z = self.z
        t = labels(self.s, z, self.m)
        self.assertEqual(t.shape, (9, 288))
        b = z.copy()
        b[:, 28:] = np.random.default_rng(556).normal(size=b[:, 28:].shape)
        for arm in range(4):
            net = Model().eval()
            v = features(torch.tensor(z[:8]))
            a = net(v)
            u = net(features(torch.tensor(b[:8])))
            torch.testing.assert_close(a[:, :28], u[:, :28], rtol=0, atol=0)
            loss = cost(a, v, torch.tensor(t[:8]), arm)
            loss.backward()
            self.assertTrue(torch.isfinite(loss))
            self.assertTrue(all(torch.isfinite(p.grad).all() for p in net.parameters()))

    def test_recorte(self):
        # Repetir desde píxeles con un decodificador detenido en el último cuadro visible.
        r = json.loads((bank(self.s) / f"meta/{self.s}.json").read_text())[0]
        pre, post = times(self.s)
        v = frames(
            bank(self.s) / "clips" / (r["key"] + ".mp4"),
            round((r["start"] - pre) * 30),
            round((pre + post) * 30) + 1,
        )
        x, m, a, d, _ = track(v)
        pick = np.r_[np.arange(66), np.round(T[28:] * 30).astype(int) - 7]
        z, b = trace(x[None, pick], a[None, pick], d[None])
        hand = truncate(self.z[:1], [v[-1][-1] - m["onset"]])
        np.testing.assert_allclose(z, hand, rtol=0, atol=1e-5)
        np.testing.assert_allclose(b, self.a[:1], atol=1e-5)
        self.assertAlmostEqual(m["onset"], self.m[0]["onset"], places=6)
        with np.load(original(self.s)) as f:
            np.testing.assert_allclose(f["x"][0, :66], x[:66], atol=1e-5)

    def test_sin_cambio(self):
        a = np.zeros((1, N, 9))
        q = np.ones_like(a)
        self.assertFalse(check(a, q, 35)[0, 3])
        self.assertFalse(check(a, 0 * q, 35)[0, 3])
        self.assertTrue(np.isfinite(profile(a, q, 35)).all())

    def test_escala(self):
        v = (1 - 10 ** (-T / 2.0))[None, :, None]
        y = (
            np.array([1.0, 0.66, 1.3])[:, None, None]
            * (v - 0.4)
            * np.linspace(0.9, 2, 9)[None, None, :]
        )
        fit = profile(y, np.ones_like(y), 55)
        np.testing.assert_allclose(fit[:, 0], 2, atol=0.30)
        self.assertTrue(np.all(fit[:, 7] > 0.9))
        self.assertLess(np.ptp(fit[:, 0]), 0.24)
        self.assertTrue(np.all(np.diff(fit[[1, 0, 2], 5]) > 0))

    def test_parcial(self):
        x, r, d, m = read(31074002)
        z, a = trace(x, r, d)
        self.assertTrue((z[:, 28:] == 0).all())
        y = labels(31074002, z, m)
        self.assertFalse(y[:, 145:154].any())
        self.assertFalse(y[:, 221 + 28 :].any())


if __name__ == "__main__":
    unittest.main()
