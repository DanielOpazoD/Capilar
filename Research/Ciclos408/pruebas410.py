"""Pruebas sin red y sin acceder al simulador."""

import unittest
from copy import deepcopy

import numpy as np

from diagnostico412 import summarize
from politica412 import decide


class Decision(unittest.TestCase):
    def setUp(self):
        self.args = [
            {"prev406": {"side": -1, "t": 6.8, "at": 12}},
            {"start": 2.3, "valid": True},
            {"drop_min": 0.13},
            {"event": 0.999, "p8": 0.02, "before": 6.7, "median": 6.8, "near": 0.998},
            {
                "support": 0.85,
                "postVote": 0.8,
                "info": 0.95,
                "progress": 0.2,
                "central": 0.1,
                "outer": 0.1,
            },
            {
                "median": 7.0,
                "before": 6.6,
                "event": 0.999,
                "near": 0.999,
                "ended": 0.999,
                "p8": 0.01,
                "Plong": 0.01,
                "at8": 0.975,
                "Pshort": 0.98,
                "spread": 0.10,
                "min": 0.96,
                "stateLow": 0.98,
                "endLow": 0.94,
                "Ps": 0.001,
                "nearLate": 0.01,
                "stop": 0.001,
            },
            0.98,
        ]

    def test_no_label_or_parent_mutation(self):
        saved = deepcopy(self.args)
        v, _, _ = decide(*self.args)
        self.assertEqual(self.args, saved)
        self.assertEqual(v["side"], -1)
        self.assertAlmostEqual(v["at"], 12.2)
        self.assertLess(v["t"], 8)

    def test_rival_applies_to_legacy_and_new(self):
        self.args[-1] = 0.02
        self.assertIsNone(decide(*self.args)[0])
        self.args[0]["prev406"] = None
        self.assertIsNone(decide(*self.args)[0])

    def test_no_track_or_no_event(self):
        self.args[1]["valid"] = False
        self.assertIsNone(decide(*self.args)[0])
        self.args[1]["valid"] = True
        self.args[-2].update(event=0.02, near=0.03, ended=0.02)
        self.assertIsNone(decide(*self.args)[0])

    def test_ambiguous(self):
        self.args[-2].update(Plong=0.65, p8=0.7, Pshort=0.47, median=7.99)
        self.assertIsNone(decide(*self.args)[0])

    def test_late_has_no_figure(self):
        self.args[3].update(p8=0.94, median=8.5)
        self.args[-2].update(
            Plong=0.97, p8=0.97, Pshort=0.01, at8=0.02, median=8.4, nearLate=0.97
        )
        v, _, _ = decide(*self.args)
        self.assertEqual(v["side"], 1)
        self.assertIsNone(v["t"])

    def test_speed_triplets(self):
        ids = np.arange(288).reshape(96, 3)
        t = np.tile([6.5, 7.5, 8.5], 96)
        seeds = np.repeat(np.arange(12), 24)
        z = summarize(t, t, ids, seeds)
        self.assertEqual(z["ordered"], 96)
        self.assertEqual(z["maeDelta"], 0)
        z = summarize(t, np.full(288, 7.5), ids, seeds)
        self.assertEqual(z["ordered"], 0)
        self.assertEqual(z["maeDelta"], 2)
