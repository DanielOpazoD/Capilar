"""Contratos de persistencia e independencia del desenlace."""

import copy
import json
import unittest
from pathlib import Path
from statistics import mean

from persistencia496 import TIMES, predict


def scene(goal=6.25, stopped=False):
    y = [max(0.12 if stopped else 0.0, 10 ** (-t / goal)) for t in TIMES]
    gain = 1 / y[0]
    signal = [x * gain for x in y]
    end = mean(y[-2:])
    decline = mean(y[-4:-2]) - end
    views = [
        dict(
            forecast=goal + i / 100,
            event=0.05 if stopped else 0.95,
            end=end,
            decline=decline,
            agreement=0.2 if stopped else 0.87,
            crossing=None if stopped else goal + i / 100,
            overshoot=None if stopped else -0.01,
            reversed=False,
        )
        for i in range(5)
    ]
    return dict(
        trajectory=dict(score=0.85, blanch=10, distance=6, area=140, anchor=[65, 73]),
        recenter=dict(used=True, reason="nuevo registro"),
        stability=dict(views=views, noise=0.005, coverage=1.0, gain=gain, spread=0.009),
        local=dict(
            curve=signal.copy(),
            gain=gain,
            uncertainty=0.006,
            first=0,
            forecast=goal,
            spread=0.01,
        ),
        occlusion=dict(
            observed=signal.copy(),
            observed8=y[15],
            end=end,
            uncertainty=0.006,
            forecast=goal,
        ),
        stationary=dict(end=end + 0.005),
    )


class TestPersistence(unittest.TestCase):
    def test_complete(self):
        r = scene()
        ref = copy.deepcopy(r)
        x = predict(r)
        self.assertEqual(ref, r)
        self.assertAlmostEqual(x["time"], 6.25, delta=0.05)
        self.assertEqual(x["side8"], -1)
        self.assertEqual(x["retained"], 4)
        self.assertTrue(0 < x["score"] <= 1)
        self.assertFalse(x["veto"])
        json.dumps(x, allow_nan=False)

    def test_stopped(self):
        x = predict(scene(stopped=True))
        self.assertIsNone(x["time"])
        self.assertTrue(x["veto"])

    def test_rebounds(self):
        r = scene()
        r["local"]["curve"][15] = 0.14 * r["local"]["gain"]
        x = predict(r)
        self.assertIsNone(x["time"])
        self.assertEqual(x["contradictions"], 1)
        self.assertLess(x["crossing"], 7)
        self.assertFalse(x["veto"])

    def test_prolonged(self):
        x = predict(scene(8.65))
        self.assertGreater(x["time"], 8)
        self.assertEqual(x["side8"], 1)

    def test_unstable_eighth(self):
        x = predict(scene(7.9))
        self.assertIsNotNone(x["time"])
        self.assertIsNone(x["side8"])

    def test_views_disagree(self):
        row = scene()
        for q in row["stability"]["views"][1:4]:
            q["agreement"] = 0.3
        x = predict(row)
        self.assertIsNone(x["time"])
        self.assertLess(x["retained"], 3)

    def test_gap_blocks_time(self):
        row = scene()
        row["occlusion"]["observed"][16] = None
        x = predict(row)
        self.assertIsNone(x["time"])
        self.assertFalse(x["veto"])

    def test_no_observation_no_veto(self):
        for obj in (None, {}, dict(scene(), stability=None), dict(scene(), local=None)):
            x = predict(obj)
            self.assertIsNone(x["time"])
            self.assertFalse(x["veto"])
            json.dumps(x, allow_nan=False)

    def test_rejected_geometry(self):
        r = scene()
        r["recenter"].update(reason="centros incompatibles", used=False)
        self.assertFalse(predict(r)["contact"])
        self.assertIsNone(predict(r)["time"])

    def test_invalid_reference(self):
        r = scene()
        r["local"]["curve"][3] = float("nan")
        x = predict(r)
        self.assertIsNone(x["time"])
        json.dumps(x, allow_nan=False)

    def test_invariance(self):
        r = scene()
        q = dict(
            r,
            key="otra",
            case="nula",
            T=8.7,
            family="modificada",
            glove=True,
            seed=-1,
            sha="abc",
            tag="otra",
            light="x",
            pair=9,
            crf=28,
            neighbor=False,
            clock=dict(event=0.0),
        )
        self.assertEqual(predict(r), predict(q))

    def test_historical_integrity(self):
        base = Path(__file__).resolve().parent
        if not (base / "Persistencia496.json").exists():
            self.skipTest("sin auditoría agregada")
        report = json.loads((base / "Persistencia496.json").read_text())
        self.assertEqual(report["held"]["all"]["raw"]["positive"], 192)
        self.assertEqual(report["held"]["all"]["raw"]["control"], 384)
        for tag in ("exam", "held"):
            g = report[tag]["all"]
            self.assertLessEqual(g["resolved"]["emitted"], g["raw"]["emitted"])


if __name__ == "__main__":
    unittest.main()
