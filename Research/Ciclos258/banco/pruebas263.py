"""Pruebas de la atribución de varianza y la comparación física por mano."""

import unittest

import numpy as np

import movimiento263 as m


class MotionTests(unittest.TestCase):
    def test_orthogonal_basis_in_actual_slot_order(self):
        np.testing.assert_array_equal(m.DESIGN @ m.DESIGN.T, 8 * np.eye(7))
        for j, arm in enumerate(m.ARMS):
            for k in (0, 1):
                p, l, motion = m.DESIGN[:3, 2 * j + k]
                self.assertEqual(p == 1, k == 0)
                self.assertEqual(l == 1, arm in ("luz", "ambos"))
                self.assertEqual(motion == 1, arm in ("movimiento", "ambos"))

    def test_pure_and_mixed_effects(self):
        x = 26 + 2 * m.P - 3 * m.M + 4 * m.M * m.L
        result = m.energy(np.stack([x, x], axis=1))
        np.testing.assert_array_equal(result, [8, 0, 18, 0, 0, 32, 0])
        score = m.share(result[None])
        self.assertAlmostEqual(score["motionAndInteractions"], 50 / 58)
        self.assertEqual(score["motionLargerThanCross"], 1)

    def test_whole_hands_have_equal_weight(self):
        result = m.share(
            np.stack([m.energy(m.P[:, None]), m.energy(99 * m.M[:, None]), np.zeros(7)])
        )
        self.assertEqual(result["active"], 2)
        self.assertEqual(result["zero"], 1)
        self.assertEqual(result["motionAndInteractions"], 0.5)
        self.assertEqual(m.share(np.zeros((3, 7))), {"active": 0, "zero": 3})

    def test_reference_difference_and_ignored_halo(self):
        raw = np.zeros((8, 39, 150, 4))
        raw[:, 1:, :13, 1] = 9
        raw[:, 1:, 13:127, 0] = 4
        raw[:, 1:, 127:135, 1] = 200
        raw[:, 1:, 135:, 1] = 6
        s = m.signals(raw)
        self.assertTrue(np.all(s["tissue"] == -4))
        self.assertTrue(np.all(s["core"] == 9))
        self.assertTrue(np.all(s["tissueMinusShaft"] == -10))

    def test_two_closes_never_look_ahead(self):
        q = m.CLOSE
        self.assertEqual(m.last_two(q, 6.375), slice(22, 24))
        self.assertEqual(m.last_two(q, 6.374), slice(21, 23))
        self.assertEqual(m.last_two(q, 6.625), slice(23, 25))
        with self.assertRaises(AssertionError):
            m.last_two(q, 10.5)

    def test_paired_loss_and_gain(self):
        obs = np.asarray([[0, 0], [0, 1], [1, 0], [1, 0], [1, 1]], dtype=bool)
        self.assertEqual(
            m.shifts(obs), {"absentBoth": 1, "lost": 2, "gained": 1, "presentBoth": 1}
        )


if __name__ == "__main__":
    unittest.main()
