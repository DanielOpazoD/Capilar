import unittest
import numpy as np
from intervenciones522 import act, regions


class Tests(unittest.TestCase):
    def test_masks(self):
        x = np.zeros((25, 19, 372), dtype=np.float32)
        x[:, :, 251:364:4] = 1
        for k in ("banda", "parpadeo", "intercambio", "sinZona"):
            v, m = act(x, k)
            self.assertEqual(m.sum(), 25 * 4 * (5 if k == "banda" else 1))
            self.assertTrue(np.array_equal(v[:, :, :248], x[:, :, :248]))
            self.assertTrue(np.array_equal(v[:, :, 348:], x[:, :, 348:]))
            d = np.abs(v - x)[:, :, 248:348].reshape(*m.shape, 4)
            self.assertFalse(d[~m].any())
            if k != "intercambio":
                self.assertTrue(d[m].any(-1).all())
        self.assertEqual(len(regions(x[0])), 4)

    def test_absent(self):
        x = np.zeros((4, 19, 372))
        for k in ("banda", "sinZona"):
            v, m = act(x, k)
            self.assertFalse(m.any())
            np.testing.assert_array_equal(v, x)
