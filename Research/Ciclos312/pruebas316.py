"""Pruebas unitarias sin usar casos de examen."""

import unittest
from unittest.mock import patch

import cv2 as cv
import numpy as np
import torch

from lector316 import batch, show
from registro313 import transform, transport
from regla316 import decide, intervals
from senal315 import predict, summarize
from tejido312 import Finger, associate, candidates, previous
from train312 import Net, loss


def scene():
    im = np.full((256, 144, 3), 45, dtype="f")
    for x in (26, 72, 118):
        cv.circle(im, (x, 85), 18, (75, 105, 185), -1)
        cv.rectangle(im, (x - 18, 85), (x + 18, 220), (75, 105, 185), -1)
    return im


def obs():
    return {
        "track": "ok",
        "post": 1,
        "loop": 0.08,
        "apart": 0.25,
        "common": 38,
        "support": 20,
        "spanT": 0.14,
        "jitter": 0.04,
        "shaft": 0.02,
        "minP": 0.95,
        "bound": 0.055,
        "weak": 0.65,
        "confidence": 0.74,
        "spanP": 0.03,
        "newT": 6.8,
        "originalT": 6.9,
        "upper": 7.6,
        "lower": 6.4,
        "spread": 0.12,
    }


def choose(t=6.6, base=False, **override):
    old = {
        "via": "adicional",
        "event": 0.99,
        "large": 0.01,
        "after": 0.01,
        "miss": 0.15,
        "floor": 0.94,
        "priorP": 0.96,
    }
    a = {"admitted": np.array([base]), "t": np.array([t])}
    with patch("regla309.spatial", return_value=(None, np.ones(1, dtype=bool))):
        res = decide(a, [obs() | override], [old])
    return {k: v[0] for k, v in res.items()}


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cv.setNumThreads(1)

    def test_contact_both_sides(self):
        im = scene()
        self.assertEqual(len(candidates(im)), 3)
        for x in (0, 143):
            covered = im.copy()
            cv.line(covered, (x, 85), (72, 85), (180, 30, 30), 30)
            selected = previous(im, covered)
            self.assertLess(abs(selected.center[0] - 72), 3)
            self.assertLess(abs(associate(selected, im).center[0] - 72), 3)

    def test_no_contact(self):
        self.assertIsNone(previous(scene(), scene()))
        self.assertFalse(candidates(np.ones_like(scene())))

    def test_lost_target(self):
        f = Finger(np.array([72, 85]), np.array([0.0, 1.0]), 18.0)
        im = scene()
        im[:, 51:95] = 45
        self.assertIsNone(associate(f, im))

    def test_similarity(self):
        x = np.random.default_rng(316).normal(0, 15, (35, 2))
        a = np.array([[1, 0.09], [-0.09, 1]])
        y = x @ a + [2, 5]
        y[:2] += 24
        r, t, _ = transform(x, y, np.ones(len(x)))
        np.testing.assert_allclose(r, a, atol=0.003)
        np.testing.assert_allclose(t, [2, 5], atol=0.05)
        self.assertIsNone(transform(x, 2 * x, np.ones(len(x))))

    def test_blank(self):
        x = np.zeros((256, 144), dtype="uint8")
        points = np.random.default_rng(316).uniform(30, 100, (32, 2)).astype("f")
        self.assertIsNone(transport(x, x, points, points))

    def test_control_no_date(self):
        m = Net(3)
        x = torch.randn(2, 38, 92)
        y = torch.zeros(2, 52)
        z = m(x)
        first = loss(z, y, m.axis)
        y[:, 1] = 9.5
        torch.testing.assert_close(first, loss(z, y, m.axis))

    def test_single_video(self):
        x = np.random.default_rng(316).normal(size=(4, 38, 92)).astype("f")
        np.testing.assert_allclose(predict(x)[2], predict(x[2:3])[0], atol=2e-5)
        x[1, 0, 3] = np.nan
        with self.assertRaises(ValueError):
            predict(x)
        with self.assertRaises(ValueError):
            summarize(x[None])

    def test_reject_labels(self):
        with self.assertRaises(ValueError):
            batch({"T": np.ones(1)}, None, [])

    def test_abstain(self):
        self.assertTrue(choose()["extra"])
        for k, v in [
            ("post", 9),
            ("loop", 2),
            ("spanT", 0.6),
            ("minP", 0.3),
            ("bound", 0.11),
            ("shaft", 0.45),
            ("weak", 0.1),
        ]:
            self.assertFalse(choose(**{k: v})["keep"])

    def test_limit(self):
        self.assertFalse(choose(t=7.95, newT=8.2, originalT=8.0)["keep"])
        self.assertFalse(choose(t=7.99, newT=8.4, base=True)["moved"])
        self.assertEqual(show(8.1), "≥8 s")
        self.assertLessEqual(abs(choose(t=6, base=True)["date"] - 6), 0.07501)
        self.assertEqual(choose(t=2, base=True)["date"], 2.0)

    def test_intervals(self):
        x = np.array([1.0, 6.0, 8.0, 9.8])
        a, b = intervals(x, np.ones(4))
        self.assertTrue(np.all((0 <= a) & (a <= x) & (x <= b) & (b <= 9.9)))

    def test_missing(self):
        z = decide(
            {"t": np.array([7.0]), "admitted": np.array([False])},
            [{"track": "contacto"}],
            [{"via": "adicional"}],
        )
        self.assertFalse(z["keep"][0])


if __name__ == "__main__":
    unittest.main()
