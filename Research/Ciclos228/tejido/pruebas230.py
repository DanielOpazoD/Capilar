"""Invariantes del registro. No se requieren fotos, videos reales ni etiquetas."""

import unittest
import numpy as np
import cv2 as cv
from evaluar230 import Reader, ANCHORS, WIDTH, HEIGHT, estimate, Tracker
from escenas230 import generate, highres, sequence, CASES
from fuentes230 import CENTER, GRID, RADIUS
from seguir230 import crease

cv.setNumThreads(1)


def material():
    shape = np.random.default_rng(512).normal(128, 19, (HEIGHT, WIDTH)).astype("f")
    sig = cv.GaussianBlur(shape, (5, 5), 0.88)
    return np.clip(sig[..., None] + np.array([-28.0, 0.0, 45.0]), 0, 255).astype("u1")


class Tests(unittest.TestCase):
    def test_inverse(self):
        for inv, truth in generate(9):
            p = cv.remap(inv, truth[:, None, :], None, cv.INTER_LINEAR)[:, 0]
            self.assertLess(float(np.max(np.linalg.norm(p - ANCHORS, axis=1))), 0.08)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Reader(material(), ANCHORS[:12])
        with self.assertRaises(ValueError):
            Reader(material(), np.zeros_like(ANCHORS))
        with self.assertRaises(ValueError):
            Reader(material(), np.full_like(ANCHORS, np.nan))

    def test_no_crease(self):
        self.assertIsNone(crease(np.zeros_like(GRID[:, :, 0]), CENTER, RADIUS))

    def test_fold(self):
        a = np.full(GRID.shape[:2], 115, "f")
        a[93:95, :] -= 22
        self.assertIn(crease(a, CENTER, RADIUS), [93, 94])

    def test_blank(self):
        blank = np.full_like(material(), 136)
        pos, m = Reader(blank, ANCHORS).track(blank)
        self.assertIsNone(pos)
        self.assertFalse(m.any())

    def test_translate(self):
        frame = material()
        d = np.array([5.0, -2.0], "f")
        moved = cv.warpAffine(frame, np.column_stack([np.eye(2), d]), (WIDTH, HEIGHT))
        p, mask = Reader(frame, ANCHORS).track(moved)
        self.assertIsNotNone(p)
        self.assertLess(np.linalg.norm(p - ANCHORS - d, axis=1).mean(), 0.3)
        self.assertGreater(mask.sum(), 7)

    def test_occlusion(self):
        a = material()
        frames, _ = sequence(a, a, 4)
        reader = Reader(a, ANCHORS)
        for img in frames[CASES.index("oculto"), 1:]:
            p, mask = reader.track(img)
            self.assertIsNone(p)
            self.assertFalse(mask.any())

    def test_reader_same_as_bench(self):
        a = material()
        test = Reader(a, ANCHORS)
        frames, _ = sequence(a, a, 6)
        b = Tracker(a, ANCHORS)
        for x in frames[0, 1:]:
            p, m = test.track(x)
            z = estimate(test, b, x)["nuevo"]
            if z is None:
                self.assertIsNone(p)
            else:
                np.testing.assert_allclose(p, z)
            np.testing.assert_array_equal(m, test.visibility(x, z))

    def test_black(self):
        a = np.zeros_like(material())
        with np.errstate(invalid="raise"):
            stack, _ = sequence(a, a, 8)
            self.assertTrue(np.isfinite(stack).all())
            highres(cv.resize(a, (192, 288)), cv.resize(a, (192, 288)), 8)

    def test_highres(self):
        a = cv.resize(material(), (2 * WIDTH, 2 * HEIGHT))
        results, t = highres(a, a, 62)
        self.assertEqual(set(results), {"previo", "base", "comprimido"})
        self.assertEqual(t.shape, (6, 13, 2))
        np.testing.assert_array_equal(
            results["base"][0, 0],
            cv.resize(a, (WIDTH, HEIGHT), interpolation=cv.INTER_AREA),
        )
        self.assertFalse(np.array_equal(results["comprimido"], results["previo"]))


if __name__ == "__main__":
    unittest.main()
