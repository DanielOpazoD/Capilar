"""Pruebas portables de la selección óptica, sin bancos previos ni videos."""

import json
import unittest

import numpy as np

from especialista429 import (
    HERE,
    NETWORK,
    OPTICAL,
    assess,
    decide,
    features,
    score,
    weights,
)


class Specialist(unittest.TestCase):
    def setUp(self):
        self.p = {"prev418": None, "prev424": None}
        self.m = dict.fromkeys(OPTICAL, 0.0)
        self.m.update(
            valid=True,
            t=6.4,
            clock=6.8,
            quality=0.5,
            green=0.5,
            blue=0.6,
            edge=0.5,
            central=0.6,
            actual=0.1,
        )
        self.q = {"info": 0.7, "correction": 0.004}
        self.a = dict.fromkeys(NETWORK, 0.0)
        self.a.update(
            zoneVote=0.65,
            weakEvent=0.84,
            p8=0.1,
            median=6.9,
            before=6.75,
            anchored=7.1,
            gapEnd=-3.1,
            gapSD=0.4,
        )
        self.prev = {"median": 6.6}

    def call(self, cross=0.9):
        return decide(self.p, self.m, self.q, self.a, 0.4, cross)

    def test_overlap(self):
        self.m.update(clock=4.0)
        self.p["prev424"] = {"side": -1, "t": 4.4}
        self.assertAlmostEqual(self.call()["time"], 4.2)
        self.m.update(clock=5.0)
        self.assertIsNone(self.call()["time"])

    def test_veto_requires_context(self):
        self.m.update(actual=0.30)
        self.a.update(zoneVote=0.2)
        self.assertTrue(self.call()["veto"])
        self.assertIsNone(self.call()["time"])
        self.m.update(clock=3.7)
        self.assertFalse(self.call()["veto"])

    def test_deficit(self):
        self.assertTrue(self.call()["extra"])
        self.a.update(gapEnd=-2.1)
        self.assertFalse(self.call()["extra"])

    def test_long(self):
        self.p["prev424"] = {"side": 1, "t": None}
        self.assertIsNone(self.call()["time"])
        self.assertFalse(self.call()["rescue"])

    def test_rescue(self):
        self.p["prev418"] = {"side": -1, "t": 3.5}
        self.m.update(clock=3.3, after8=0.05)
        self.assertTrue(self.call(0.5)["rescue"])
        self.assertAlmostEqual(self.call(0.5)["time"], 3.4)
        self.m.update(disagreement=-1.2)
        self.assertFalse(self.call(0.5)["rescue"])

    def test_profile(self):
        self.m.update(valid=False)
        s = assess(self.p, self.m, self.prev, self.q, self.a, 0.8, 0.2, 0.4)
        self.assertTrue(s["veto"])
        self.assertIsNone(s["time"])

    def test_single(self):
        def run():
            return assess(self.p, self.m, self.prev, self.q, self.a, 0.8, 0.2, 0.4)

        s = run()
        self.m.update(seed=5, T=1.2, case="llega", crf=28, tag="sim")
        self.assertEqual(run(), s)
        x = features(self.m, self.prev, self.q, self.a, 0.8, 0.2, 0.4)
        self.assertEqual(x.shape, (40,))
        self.assertAlmostEqual(score(np.stack([x, x]), weights())[1], s["cross"])
        self.m.update(quality=float("nan"))
        with self.assertRaises(ValueError):
            run()

    def test_history(self):
        report = json.loads((HERE / "Especialista429.json").read_text())
        for variant in ("oof", "fitted"):
            r = report[variant]
            self.assertEqual(r["newFP"] + r["newUnder"], 0)
            for k in ("fast", "slow"):
                self.assertGreater(r["expert"][k]["hit"], r["prev424"][k]["hit"])
                self.assertLess(r["expert"][k]["mae"], r["prev424"][k]["mae"])
