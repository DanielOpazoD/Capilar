"""El exterior de una imagen no puede simular el borde de un dedo."""

import unittest

from silueta160 import evidence, np


class Border(unittest.TestCase):
    def setUp(self):
        self.xy = np.tile([72.0, 91.0], (13, 1))
        self.xy[5, 0] += 22
        self.xy[9, 0] -= 22
        self.xy[7, 1] += 18
        self.xy[11, 1] -= 18
        self.frame = np.full((256, 144, 3), 130, np.uint8)

    def test_uniform(self):
        self.assertLess(evidence(self.frame, self.xy), 0.001)

    def test_opposite(self):
        self.frame[:, :37] = 50
        self.assertLess(evidence(self.frame, self.xy), 0.001)
        self.frame[:, 107:] = 50
        self.assertGreater(evidence(self.frame, self.xy), 60)

    def test_clipped(self):
        self.frame[:, 52:] = 15
        self.assertLess(evidence(self.frame, self.xy - [52, 0]), 0.001)

    def test_degenerate(self):
        self.xy[5] = self.xy[9]
        self.assertEqual(evidence(self.frame, self.xy), 0.0)


if __name__ == "__main__":
    unittest.main()
