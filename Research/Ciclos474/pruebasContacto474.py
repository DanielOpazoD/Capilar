"""Pruebas de geometría del operador, separadas del rendimiento temporal."""

import unittest
import cv2 as cv
import numpy as np
import contacto474 as c


def example(color=(140, 100, 80), moving=True):
    images = []
    for time in c.TIMES:
        im = np.full((256, 144, 3), 45, "u1")
        x = int(66 + max(0, time) * 380) if moving else 66
        cv.line(im, (x, 96), (x + 120, 96), color, 40)
        images.append(im)
    return np.stack(images)


class Contact(unittest.TestCase):
    def test_occlusion_without_motion(self):
        self.assertIsNone(c.footprint(example(moving=False)))

    def test_lateral(self):
        for im in (example(), example((100, 153, 193))):
            mask, tip, radius = c.footprint(im)
            self.assertTrue(mask[96, 66])
            self.assertFalse(mask[200, 55])
            self.assertLess(np.linalg.norm(tip - [66, 96]), 6.0)
            self.assertLess(abs(radius - 20), 5.0)

    def test_opposite(self):
        a = example()
        p = c.footprint(a)[1]
        u = c.footprint(a[:, :, ::-1])[1]
        np.testing.assert_allclose([143 - p[0], p[1]], u, atol=0.5)

    def test_vertical(self):
        a = np.full((len(c.TIMES), 256, 144, 3), 45, "u1")
        for im, time in zip(a, c.TIMES, strict=True):
            y = int(90 + max(0, time) * 600)
            cv.line(im, (80, y), (80, y + 220), (100, 140, 60), 40)
        p = c.footprint(a)[1]
        self.assertLess(np.linalg.norm(p - [80, 90]), 6.0)

    def test_missing(self):
        for anchor in (None, [-8, 96], [142, 72], [55, np.nan], [np.inf, 8], [6]):
            r = c.predict(None, 6, dict(anchor=anchor))
            self.assertIsNone(r["score"])
            self.assertIsNone(r["blanch"])
        self.assertIsNone(c.decode(None, -1))

    def test_blank(self):
        a = np.zeros((256, 144, 3), "u1")
        self.assertIsNone(
            c.observe(a, np.stack([a] * len(c.TIMES)), np.array([70, 96]))["score"]
        )


if __name__ == "__main__":
    unittest.main()
