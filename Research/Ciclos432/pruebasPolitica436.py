import unittest

from politica436 import decide


class Single(unittest.TestCase):
    def setUp(self):
        self.history = {"prev430": None}
        self.m = {"valid": 1, "start": 2.0, "quality": 0.47}
        self.b = {"weakEvent": 0.90, "gapEnd": -3, "before": 7.04, "median": 7.12}
        self.gpu = {"cross": 0.96, "joint": 0.50, "late": 0.12}
        self.space = {"cross": 0.92, "lost": 0.01}
        self.clock = {"time": 7.23, "before": 7.08, "late": 0.14}

    def call(self, **kw):
        return decide(
            self.history,
            self.m,
            self.b,
            self.gpu,
            self.space,
            self.clock,
            0.65,
            0.1,
            **kw,
        )[0]

    def test_recovery(self):
        self.assertEqual(self.call(), {"t": 7.08, "at": 11.9, "side": -1})
        self.assertEqual(self.call(specialist=False)["t"], 7.04)
        self.m["valid"] = 0
        self.assertIsNone(self.call())

    def test_vetoes(self):
        for d, k, v in [
            (self.b, "gapEnd", -2),
            (self.gpu, "late", 0.25),
            (self.gpu, "joint", 0.30),
            (self.clock, "late", 0.25),
            (self.clock, "before", 7.7),
            (self.space, "lost", 0.21),
            (self.space, "cross", 0.75),
        ]:
            with self.subTest(k=k):
                old = d[k]
                d[k] = v
                self.assertIsNone(self.call())
                d[k] = old

    def test_existing(self):
        prev = {"t": 6.7, "at": 11.9, "side": -1}
        self.history["prev430"] = prev
        self.assertAlmostEqual(self.call()["t"], 6.7 + 0.75 * 0.38)
        self.gpu["late"] = 0.20
        self.assertAlmostEqual(self.call()["t"], 6.7 + 0.75 * 0.53)
        self.clock["time"] = 8.7
        self.assertAlmostEqual(self.call()["t"], 6.7 + 0.75 * 0.55)
        prev["t"] = 7.92
        self.assertEqual(self.call(), prev)
        self.space["lost"] = 0.35
        self.assertIsNone(self.call())
        self.assertEqual(self.call(area=False), prev)

    def test_long(self):
        prev = {"t": None, "side": 1, "at": 11.9}
        self.history["prev430"] = prev
        self.assertEqual(self.call(), prev)
