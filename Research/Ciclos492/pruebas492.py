"""Comprobaciones de tiempo, censura, retirada y ausencia de atajos del simulador."""

import json
import unittest

from ventanas492 import predict


def video(t=7.5, u=0.008, stop=0):
    def d(x):
        return max(10 ** (-x / t), stop)

    gain = 1 / d(0.5)
    curve = [gain * d(0.5 * (i + 1)) for i in range(19)]
    end = 0.5 * (d(9) + d(9.5))
    net = dict(
        point=t,
        event=0.99,
        end=0.98,
        recovery=[1 - d(0.5 + 0.25 * i) for i in range(38)],
    )
    return dict(
        valid=True,
        local=dict(
            curve=curve,
            gain=gain,
            uncertainty=u,
            left=end,
            right=end,
            near=end,
            far=end,
            event=0.99,
        ),
        stability=dict(crossing=t),
        surface=dict(support=1),
        occlusion=dict(observed=curve.copy()),
        clock=net,
        boundary=net.copy(),
    )


class Tests(unittest.TestCase):
    def test_separate_times(self):
        for u, delay in [(0.008, 0.5), (0.018, 1.0), (0.028, 1.5)]:
            r = predict(video(u=u))
            self.assertAlmostEqual(r["candidate"], 7.5)
            self.assertEqual(r["time"], r["candidate"])
            self.assertEqual(r["delay"], delay)
            self.assertAlmostEqual(r["confirmedAt"], 7.5 + delay)
            self.assertEqual(r["readAt"], 9.9)
            self.assertEqual(len(r["windows"]), 3)
            json.dumps(r, allow_nan=False)

    def test_boundary(self):
        for t in (7.5, 8.0, 8.5):
            p = predict(video(t=t))
            self.assertAlmostEqual(p["time"], t)
            self.assertEqual(p["crossedAt8"], t <= 8)

    def test_interpolated_witnesses(self):
        p = predict(video(7.7))
        self.assertAlmostEqual(p["time"], 7.7, delta=0.02)
        self.assertEqual(p["firstFrameAt"], 8.5)
        self.assertLess(p["confirmedAt"], p["firstFrameAt"])

    def test_limited_horizon(self):
        r = predict(video(9.2))
        self.assertIsNotNone(r["candidate"])
        self.assertIsNone(r["time"])
        self.assertFalse(r["veto"])
        self.assertTrue(all(w["through"] is None for w in r["windows"]))

    def test_stop(self):
        for d in (0.105, 0.11):
            r = predict(video(stop=d))
            self.assertIsNotNone(r["forecast"])
            self.assertIsNone(r["candidate"])
            self.assertIsNone(r["time"])

    def test_never_restart(self):
        s = video()
        s["local"]["curve"][15] = 0.16 * s["local"]["gain"]
        s["stability"].update(veto=True, reversed=True, reversals=4)
        r = predict(s)
        self.assertAlmostEqual(r["candidate"], 7.5)
        self.assertTrue(r["veto"])
        self.assertIsNone(r["time"])

    def test_late_reversal(self):
        s = video()
        s["local"]["curve"][-1] = 0.16 * s["local"]["gain"]
        r = predict(s)
        self.assertIsNotNone(r["firstPassAt"])
        self.assertIsNone(r["confirmedAt"])
        self.assertIsNone(r["time"])
        self.assertTrue(r["veto"])

    def test_missing_frames(self):
        for i in (13, 15, 18):
            s = video()
            s["local"]["curve"][i] = None
            r = predict(s)
            self.assertIsNone(r["time"])
            self.assertFalse(r["veto"])

    def test_stalled_neighbor(self):
        s = video()
        s["occlusion"]["observed"][-3:] = [0.082, 0.08, 0.079]
        r = predict(s)
        self.assertTrue(r["flat"])
        self.assertIsNone(r["time"])

    def test_incompatible_network(self):
        s = video()
        s["clock"]["recovery"] = [0.89] * 38
        r = predict(s)
        self.assertTrue(r["sustained"])
        self.assertIsNone(r["time"])

    def test_missing(self):
        for x in [
            None,
            {},
            dict(video(), valid=False),
            dict(video(), clock={}),
            dict(video(), local=dict(gain=float("inf"))),
        ]:
            result = predict(x)
            self.assertIsNone(result["time"])
            json.dumps(result, allow_nan=False)

    def test_label_invariance(self):
        s = video()
        tagged = dict(
            s,
            case="detenida",
            T=6.9,
            tag="otra",
            seed=123,
            crf=28,
            pair="x",
            opt=0.98,
            limit=0.89,
            valid=1,
            sha="q",
            key="q",
            origin=99,
            start=55,
        )
        self.assertEqual(predict(s), predict(tagged))


if __name__ == "__main__":
    unittest.main()
