import unittest

from politica442 import reader


class Policy(unittest.TestCase):
    def setUp(self):
        self.m = {"valid": 1, "quality": 0.6, "start": 1.2}
        self.b = {"median": 7.1, "gapEnd": -3}
        self.g = {"late": 0.1, "cross": 0.9}
        self.s = {"lost": 0.1, "cross": 0.95}
        self.h = {"before": 6.9, "time": 7.2, "late": 0.1}
        self.net = {
            "late": 0.1,
            "cross": 0.92,
            "last": 0.03,
            "margin": 0.02,
            "harm": 0.35,
            "gain": 0.1,
        }
        self.obs = {"cross": 0.88, "time": 6.92}

    def run_policy(self, old=None, **kw):
        return reader(
            old,
            self.m,
            self.b,
            self.g,
            self.s,
            self.h,
            0.5,
            0.1,
            self.net,
            self.obs,
            7.0,
            6.9,
            **kw,
        )[0]

    def test_single_gate(self):
        self.assertEqual(self.run_policy(), {"t": 6.9, "at": 1.2 + 9.9, "side": -1})
        for d, k, v in [
            (self.m, "valid", 0),
            (self.net, "margin", 0),
            (self.net, "last", 0),
            (self.g, "late", 0.2),
            (self.s, "lost", 0.2),
            (self.obs, "time", 6.3),
            (self.obs, "cross", 0.8),
        ]:
            with self.subTest(field=k):
                prior = d[k]
                d[k] = v
                self.assertIsNone(self.run_policy())
                d[k] = prior

    def test_long(self):
        self.b["median"] = 8.2
        self.net["late"] = self.h["late"] = self.g["late"] = 0.85
        self.assertEqual(self.run_policy(), {"t": None, "at": 1.2 + 9.9, "side": 1})
        self.net["late"] = 0.70
        self.assertIsNone(self.run_policy())

    def test_veto_and_bound(self):
        old = {"t": 7.0, "at": 11.1, "side": -1}
        self.h["time"] = 8.2
        self.assertAlmostEqual(self.run_policy(old)["t"], 7.3375)
        old["t"] = 7.9
        self.assertEqual(self.run_policy(old), old)
        self.obs["cross"] = 0.24
        self.assertIsNone(self.run_policy(old))
        self.assertEqual(self.run_policy(old, observer=False), old)
