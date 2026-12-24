"""Fronteras de salida del lector retrospectivo."""

import unittest

from politica424 import decide


class Decision(unittest.TestCase):
    def setUp(self):
        self.old = {"prev418": None}
        self.m = {
            "valid": 1,
            "start": 1.6,
            "quality": 0.65,
            "noise": 0.60,
            "t": 6.8,
            "step": 0.27,
        }
        self.a = {
            "event": 0.99,
            "p8": 0.03,
            "Plong": 0.03,
            "median": 6.8,
            "before": 6.7,
            "weakEvent": 0.98,
            "anchorSD": 0.1,
            "anchored": 6.8,
            "clockEffect": 0.1,
            "spread": 0.2,
            "gap8": -3,
            "gapSD": 0.21,
            "gapEnd": -5.2,
            "zoneVote": 0.96,
            "zoneFloor": 0.88,
            "zoneSD": 0.02,
            "ended": 0.99,
            "min": 0.9,
        }
        self.q = {"info": 0.96, "correction": 0.002}

    def call(self):
        return decide(
            self.old, self.m, self.a, self.q, self.a, 0.99, 0.02, 0.99, precomputed=6.76
        )[0]

    def test_missing(self):
        self.m["valid"] = 0
        self.assertIsNone(self.call())

    def test_new(self):
        out = self.call()
        self.assertTrue(6 < out["t"] < 7)
        self.assertAlmostEqual(out["at"], 11.5)

    def test_no_event(self):
        self.a.update(event=0.22, weakEvent=0.18)
        self.assertIsNone(self.call())

    def test_pending(self):
        self.a["gapEnd"] = 1.2
        self.assertIsNone(self.call())

    def test_long(self):
        self.old["prev418"] = {"side": 1, "at": 11.5, "t": None}
        self.m["t"] = 8.1
        self.a.update(median=8.3, anchored=8.2, p8=0.88, Plong=0.90, gap8=1)
        self.assertEqual(self.call(), {"side": 1, "at": 11.5, "t": None})

    def test_border(self):
        self.a.update(median=7.97, p8=0.50, Plong=0.5, anchored=8.1)
        self.assertIsNone(self.call())
