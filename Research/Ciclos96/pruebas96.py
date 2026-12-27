"""Casos analíticos sin abrir los exámenes congelados."""

import unittest
import numpy as np
from campo96 import supplement, truth, read, path
from rescate96 import admit, choose


class Tests(unittest.TestCase):
    def test_reference(self):
        x = np.zeros((3, 38, 96), "f")
        prior = np.zeros((3, 38, 37), "f")
        rgb = np.ones((3, 39, 15, 4), "f") * 128
        rgb[:, 1:, :, :3] += np.arange(38)[None, :, None, None]
        a = supplement(x, prior, rgb)
        self.assertLess(abs(a[:, :, 133:172]).max(), 0.00001)
        rgb[:, 1:, :13, 1] -= 8
        a = supplement(x, prior, rgb)
        np.testing.assert_allclose(a[:, :, 134:172:3], -0.5, atol=1.0e-6)

    def test_no_revisions(self):
        old = np.array([3.0, -1.0, -1.0, -1.0])
        ev = (
            np.ones((4, 1)),
            np.array([8.0, 2.0, 3.0, 10.0])[:, None],
            np.array([1, 1, 0, 1], bool),
        )
        np.testing.assert_equal(admit(old, ev, 0, 0, 0.5), [3.0, 2.0, -1.0, -1.0])

    def test_unseen_false(self):
        old = np.array([1.6, 6.8, -1.0, -1.0])
        t = np.array([1.5, 6.9, 3.0, -1.0])
        ev = (
            np.array([1.0, 1.0, 3.0, 4.0])[:, None],
            np.array([1.0, 7.0, 3.0, 5.0])[:, None],
            np.ones(4, bool),
        )
        p, b = choose(ev, old, t, np.zeros(4))
        self.assertEqual(b["opened"], 0)
        self.assertGreater(p["cut"], 4)

    def test_ideal(self):
        rr = [r for r in read(path(84) / "registros.json") if r["idx"] is not None]
        d, c = truth(84, rr)
        self.assertTrue(np.isfinite(c).all())
        self.assertLess(
            abs(c[[i for i, r in enumerate(rr) if r["slot"] == 4]]).max(), 0.0001
        )

    def test_disjoint(self):
        from motor96 import development

        rows, a = development()
        self.assertEqual(len(rows), len(a.x))
        self.assertEqual(len({r["seed"] for r in rows}), 192)
        self.assertTrue(all(np.isfinite(z).all() for z in (a.x, a.v, a.rgb)))


if __name__ == "__main__":
    unittest.main()
