"""Pruebas de tiempo, geometría y efectos del códec con entrada sintética."""

import unittest

import cv2 as cv
import numpy as np
from fuentes230 import ANCHORS, CENTER, GRID

from simular235 import LINEAR, TIMES, camera, compress, pairs, project, remaining

cv.setNumThreads(1)


class Simulator(unittest.TestCase):
    def test_target(self):
        for t in [1.5, 2, 4, 6, 8]:
            for shape in [0.8, 1, 1.55]:
                for pause in [0, 0.2]:
                    y = remaining(np.array([0, t, t + 1]), t, shape, pause)
                    self.assertAlmostEqual(y[0], 1.0)
                    self.assertAlmostEqual(y[1], 0.1)
                    self.assertLess(y[2], 0.1)
                    self.assertLessEqual(
                        np.diff(remaining(TIMES, t, shape, pause)).max(), 0.0
                    )

    def test_sampling(self):
        self.assertEqual(len(TIMES), 40)
        self.assertEqual(TIMES[0], 0.0)
        self.assertEqual(TIMES[-1], 9.75)
        self.assertTrue(np.array_equal(camera(LINEAR), np.arange(256)))

    def test_geometry(self):
        inv, q = project(0.65, 0.20, np.array([6.0, -4.0], "f"), 0.25, 1.25)
        self.assertGreater(float(np.linalg.norm(q[0] - CENTER)), 1.0)
        repro = cv.remap(inv, q[:, None], None, cv.INTER_LINEAR)[:, 0]
        self.assertLess(np.max(np.linalg.norm(repro - ANCHORS, axis=1)), 0.09)

    def test_prefix(self):
        ref = np.random.default_rng(60).integers(
            70, 200, (*GRID.shape[:2], 3), dtype="u1"
        )
        series = list(pairs(ref, 255 - ref, 2, 21347))
        first = series[0][2][0][0]
        final = series[-1][2][1][0]
        self.assertTrue(first.covered)
        self.assertFalse(final.covered)
        self.assertGreater(final.signal / first.signal, 0.10)
        self.assertLess(series[-1][2][0][0].signal / first.signal, 0.1)
        common = [
            i for i, (_, _, s) in enumerate(series) if s[0][0].signal == s[1][0].signal
        ]
        raw = np.stack(
            [np.stack([s[i][1].bgr for _, _, s in series]) for i in range(2)]
        )
        for v in [raw, compress(raw)]:
            np.testing.assert_array_equal(v[0, common], v[1, common])
            self.assertTrue(np.any(v[0, -1] != v[1, -1]))


if __name__ == "__main__":
    unittest.main()
