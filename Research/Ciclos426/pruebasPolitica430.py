"""La confirmación y la cifra son decisiones distintas."""

import unittest

from politica430 import decide


class Decision(unittest.TestCase):
    def setUp(self):
        self.old = {"prev424": None, "prev418": None, "anterior": None}
        self.m = {"start": 2.1, "valid": 1, "clock": 6.8, "quality": 0.65}
        self.a = {
            "median": 6.8,
            "before": 6.8,
            "weakEvent": 0.97,
            "event": 0.99,
            "p8": 0.03,
            "anchorSD": 0.12,
            "gap8": -2.1,
            "gapEnd": -4,
            "gapSD": 0.3,
            "zoneVote": 0.85,
        }
        self.context = {
            "cross": 0.96,
            "time": None,
            "rescue": False,
            "extra": False,
            "veto": False,
        }

    def call(self):
        return decide(
            self.old,
            self.m,
            self.a,
            {"info": 0.97},
            self.a,
            0.98,
            0.03,
            0.92,
            self.a,
            6.81,
            self.context,
            override=6.75,
        )[0]

    def test_recovery(self):
        r = self.call()
        self.assertTrue(6.6 < r["t"] < 6.9)
        self.assertAlmostEqual(r["at"], 12)
        self.assertEqual(r["side"], -1)

    def test_pending(self):
        self.a["gapEnd"] = 1.1
        self.assertIsNone(self.call())

    def test_missing(self):
        self.m["valid"] = 0
        self.assertIsNone(self.call())

    def test_prolonged(self):
        self.m["clock"] = 8.2
        self.a.update(median=8.2, p8=0.92, gap8=1.8)
        self.assertEqual(self.call(), {"side": 1, "t": None, "at": 12})

    def test_no_flip(self):
        self.old["prev424"] = {"side": -1, "t": 7.999, "at": 12}
        self.a["before"] = 8.3
        self.assertTrue(self.call()["t"] < 8)

    def test_frozen(self):
        self.old["prev424"] = {"side": 1, "t": None, "at": 12}
        self.assertIsNone(self.call()["t"])
