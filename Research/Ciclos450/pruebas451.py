import json
import unittest
from unittest.mock import patch

import numpy as np

import optica451 as o
from evaluar451 import fit, metrics, pairs


class Test451(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = json.loads((o.HERE / "Desarrollo451.json").read_text())

    def test_low_information(self):
        for y in (
            None,
            np.zeros((10, 64, 64), np.uint8),
            np.broadcast_to(np.arange(64, dtype=np.uint8), (10, 64, 64)),
        ):
            self.assertIsNone(o.features(y))
        with patch.object(o, "read", return_value=None):
            r = o.predict("irrelevante")
            self.assertIsNone(r["score"])
            self.assertIsNone(r["high"])

    def test_bad_shapes(self):
        for bad in [
            np.ones((9, 64, 64), np.uint8),
            np.ones((10, 67, 64), np.uint8),
            np.ones((10, 64, 64), float),
        ]:
            with self.assertRaises(ValueError):
                o.features(bad)

    def test_grid(self):
        rng = np.random.default_rng(451)
        field = np.repeat(
            np.repeat(rng.integers(20, 180, (10, 4, 4), dtype=np.uint8), 16, 1), 16, 2
        )
        v = o.features(field)
        self.assertGreater(v["block16"], v["block8"])
        self.assertGreater(v["block8"], v["block4"])
        with self.assertRaises(ValueError):
            o.score(dict(v, still=np.inf), o.model())

    def test_filename_independent(self):
        seq = np.random.default_rng(451).integers(0, 255, (10, 64, 64), np.uint8)
        with patch.object(o, "read", return_value=seq):
            self.assertEqual(o.predict("alarma_crf28.mp4"), o.predict("RGB.mov"))

    def test_extraction(self):
        import cv2 as cv

        rng = np.random.default_rng(454)
        seq = rng.integers(5, 200, (80, 64, 64, 3), np.uint8)

        class Stream:
            pos = -1

            def grab(self):
                self.pos += 1
                return self.pos < len(seq)

            def retrieve(self):
                return True, seq[self.pos]

            def release(self):
                self.closed = True

        src = Stream()
        with patch.object(cv, "VideoCapture", return_value=src):
            a = o.read("ignored")
        self.assertEqual(a.shape, (10, 64, 64))
        self.assertTrue(src.closed)
        self.assertEqual(src.pos, 67)
        for i, j in enumerate([0, 1, 7, 8, 22, 23, 44, 45, 66, 67]):
            np.testing.assert_array_equal(a[i], cv.cvtColor(seq[j], cv.COLOR_BGR2GRAY))

    def test_loo(self):
        rr = self.dev["observations"]
        self.assertEqual(len(rr), 256)
        self.assertEqual(len({r["hand"] for r in rr}), 32)
        for h in {r["hand"] for r in rr}:
            weights = fit([r for r in rr if r["hand"] != h])
            test = [r for r in rr if r["hand"] == h]
            self.assertEqual(len(test), 8)
            for r in test:
                self.assertAlmostEqual(
                    o.score(r["features"], weights), r["score"], places=6
                )
        self.assertEqual(metrics(rr), self.dev["summary"])
        self.assertEqual(pairs(rr), self.dev["paired"])
        full = fit(rr)
        for r in rr:
            self.assertAlmostEqual(
                o.score(r["features"], o.model()),
                o.score(r["features"], full),
                places=6,
            )
