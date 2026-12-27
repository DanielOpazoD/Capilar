"""Verificaciones portátiles del experimento óptico, sin acceso a otras series."""

import json
import unittest

import numpy as np

import color391 as c


class Packet(unittest.TestCase):
    def test_format(self):
        y = np.linspace(-42.23, 41.63, 38)
        for hz, length in ((1, 20), (2, 38), (4, 76)):
            buf = c.encode(y, hz)
            self.assertEqual(len(buf), length)
            idx, v = c.decode(buf, hz)
            self.assertLessEqual(abs(v - y[idx]).max(), 1 / 128)
            self.assertTrue(np.array_equal(v, c.interpolate(buf, hz)[idx]))
            self.assertEqual(c.interpolate(buf, hz)[-1], v[-1])

    def test_bad_data(self):
        for y in (np.zeros(37), np.full(38, np.nan), np.full(38, 512.0)):
            with self.assertRaises(ValueError):
                c.encode(y, 1)
        with self.assertRaises(ValueError):
            c.encode(np.ones(38), 3)
        with self.assertRaises(ValueError):
            c.decode(bytes(38), 4)
        with self.assertRaises(ValueError):
            c.decode(bytes(19), 1)

    def test_fusion(self):
        rng = np.random.default_rng(391)
        z = rng.standard_normal(38)
        raw = rng.standard_normal(38)
        v = c.kernel(rng.standard_normal((20, 38)))
        self.assertGreater(np.linalg.eigvalsh(v).min(), 0)
        for hz in (1, 2, 4):
            p = c.encode(z, hz)
            i, obs = c.decode(p, hz)
            f = c.fuse(raw, p, hz, v)
            np.testing.assert_array_equal(f[i], obs)
            if hz == 4:
                np.testing.assert_array_equal(f, c.interpolate(p, hz))

    def test_constant(self):
        z = np.zeros(38)
        for u in c.methods(z, z, z, z, np.eye(38), np.eye(38)).values():
            np.testing.assert_array_equal(u, z)

    def test_temporal_leakage(self):
        y = np.zeros((3, 2, 38))
        y[:2, 1, 20:] = 1
        z = y.copy()
        z[0, 1, 15] = 1
        z[1, 1, 19] = 1
        z[2, 1, 10] = 1
        self.assertEqual(c.early(z, y), {"traceable": 2, "before": 2, "second": 1})
        self.assertEqual(c.early(y, y)["before"], 0)

    def test_no_future(self):
        rng = np.random.default_rng(391)
        v = c.kernel(rng.standard_normal((80, 38)))
        direct, rgb = rng.standard_normal((2, 38))
        for hz in (1, 2):
            ref = c.causal(direct, c.encode(rgb, hz), hz, v)
            for i in range(1, 38):
                a, b = direct.copy(), rgb.copy()
                a[i:] += 20
                b[i:] -= 16
                pred = c.causal(a, c.encode(b, hz), hz, v)
                np.testing.assert_array_equal(ref[:i], pred[:i])

    def test_blind(self):
        rng = np.random.default_rng(391)
        x = rng.standard_normal((2, 2, 38, 13))
        a = c.expand(x)
        self.assertEqual(a.shape, (2, 2, 38, 49))
        np.testing.assert_array_equal(a[..., :13], x)
        np.testing.assert_array_equal(a[1, 0], c.expand(x[1, 0]))


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((c.HERE / "Perfiles391.json").read_text())
        cls.summary = json.loads((c.HERE / "Color391.json").read_text())

    def test_split(self):
        fit = self.data["fitted"]
        self.assertEqual(len(set(fit["seeds"])), 40)
        self.assertEqual(len(set(fit["feeds"])), 80)
        used = set(fit["feeds"])
        self.assertEqual(len(self.data["cases"]), 100)
        for r in self.data["cases"]:
            self.assertNotIn(r["seed"], fit["seeds"])
            self.assertLess(r["stop"], 0.9)
            self.assertGreaterEqual(r["T"], 6)
            for digest in r["hashes"]["encoded"][0]:
                self.assertNotIn(digest, used)
                used.add(digest)

    def test_impossible(self):
        for i, rate in enumerate(c.RATES, 1):
            for r in self.data["cases"]:
                if len(set(r["hashes"]["decoded"][i])) == 1:
                    for name in ("direct", "corrected", "blind"):
                        a, b = r[rate][name]
                        np.testing.assert_array_equal(a, b)

    def test_replay(self):
        report = c.summary(self.data)
        for rate in c.RATES:
            self.assertEqual(report[rate]["early"], self.summary[rate]["early"])
            for key, row in report[rate]["results"].items():
                target = self.summary[rate]["results"][key]
                self.assertEqual(row["positive"] + row["equal"] + row["negative"], 100)
                for field in row:
                    self.assertAlmostEqual(row[field], target[field], places=9)
            self.assertLessEqual(report[rate]["results"]["aux4"]["tail"], 1 / 128)

    def test_controls(self):
        a, b = [self.summary[rate]["results"] for rate in c.RATES]
        for k in ("aux1", "aux2", "aux4"):
            self.assertEqual(a[k], b[k])
        for name in c.RATES:
            self.assertEqual(len(self.data["fitted"]["params"][name]["coef"]), 13)


if __name__ == "__main__":
    unittest.main()
