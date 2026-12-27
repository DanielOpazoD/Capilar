"""Contratos de la captura simulada y el diagnóstico privado."""

import json
import unittest

import numpy as np

from camara386 import (
    HERE,
    compact_score,
    compare_late,
    crossing,
    paired,
    robust_reference,
    score,
    sensitivity,
    witness_score,
)


def calibration(block=36):
    return {
        "schema": "capilar-calibration-340",
        "windowMS": 250,
        "pairs": 360,
        "skipped": 0,
        "gaps": 0,
        "dropped": 0,
        "bins": [
            {
                "zone": 7,
                "block": block,
                "count": 7,
                "cameraDelta": [0.25, 0.0, 0.0],
                "movieDelta": [-0.1, 0.0, 0.0],
                "meanAbsoluteLoss": [0.35, 0.0, 0.0],
            }
        ],
    }


def stimulus():
    colors = np.ones((360, 13)) * 55
    colors[30:60] = 45
    colors[60:] = 45 + 10 * (1 - 10 ** (-np.arange(300)[:, None] / (30 * 7)))
    return colors


class Checks(unittest.TestCase):
    def test_known(self):
        t = np.arange(360) / 30
        tc, _ = crossing(t, stimulus())
        self.assertEqual(tc, 7.0)
        flat, _ = crossing(t, np.ones((360, 13)))
        self.assertIsNone(flat)

    def test_brief_and_stop(self):
        d = stimulus()
        d[60:] = np.minimum(d[60:], 53.95)
        d[200:207] = 55
        self.assertIsNone(crossing(np.arange(360) / 30, d)[0])

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            compare_late(dict(calibration(), schema="capilar-direct-328"), 2)
        with self.assertRaises(ValueError):
            compare_late(calibration(), float("nan"))

    def test_weak(self):
        d = calibration()
        s = compare_late(d, 2)
        self.assertEqual(
            (s["reversed"], s["informative"], s["observedBins"]), (1, 1, 1)
        )
        self.assertIsNone(s["t90"])
        self.assertFalse(s["centerComplete"])
        d["bins"][0].update(cameraDelta=[0.05, 0, 0], movieDelta=[0, 0, 0])
        s = compare_late(d, 2)
        self.assertEqual((s["faint"], s["faintNearZero"]), (1, 1))

    def test_gap(self):
        d = calibration()
        d["gaps"] = 1
        self.assertTrue(compare_late(d, 2)["interruptionsInTake"])
        d["bins"] *= 2
        with self.assertRaises(ValueError):
            compare_late(d, 2)

    def test_inputs(self):
        for bad in ([-0.1, 0, 0], [0.2, 0, 0], [True, 0, 0], [float("nan"), 0, 0]):
            d = calibration()
            d["bins"][0]["meanAbsoluteLoss"] = bad
            with self.assertRaises(ValueError):
                compare_late(d, 2)

    def test_timing(self):
        d = stimulus()
        t = np.arange(360) / 30
        row = {
            "scene": {"ceiling": 1, "t90": 7},
            "summary": calibration(),
            "sourceRG": d,
            "movieRG": d,
            "pts": t,
            "decoded": t,
            "bytes": 5000,
        }
        r = paired(row)
        self.assertEqual((r["maeLatePP"], r["movCross"]), (0, 7.0))
        for x in (t + 0.0041, t - 0.1, t[:-1], t[::-1], np.zeros_like(t)):
            with self.assertRaises(ValueError):
                paired(dict(row, decoded=x))

    def test_edges(self):
        for b in (33, 40):
            self.assertEqual(compare_late(calibration(b), 2)["observedBins"], 0)
        for b in (34, 39):
            self.assertEqual(compare_late(calibration(b), 2)["observedBins"], 1)

    def test_bound(self):
        stamp = np.arange(120) / 10
        colors = stimulus()[::3]
        ramp = np.clip((stamp - 2) / 8, 0, 1)
        x = robust_reference(stamp, colors + 0.10 * ramp[:, None], 0.10 * ramp)
        self.assertTrue(x["first"] <= x["value"] <= x["last"] < 8)
        flat = colors.copy()
        flat[20:] = np.minimum(flat[20:], 53.95)
        y = robust_reference(stamp, flat + 0.10 * ramp[:, None], np.zeros(120))
        self.assertIsNotNone(y["naive"])
        self.assertEqual(y["status"], "cruce incierto")
        self.assertIsNone(y["value"])
        with self.assertRaises(ValueError):
            robust_reference(stamp, colors, ramp[:-1])
        with self.assertRaises(ValueError):
            robust_reference(stamp, colors, ramp, -0.1)

    def test_witness(self):
        d = json.loads((HERE / "Camara386.json").read_text())
        self.assertEqual(d["witness"], witness_score(d["rows"]))
        for r in d["rows"]:
            for k, case in r.get("witness", {}).items():
                if case["value"] is not None:
                    self.assertTrue(case["first"] <= case["value"] <= case["last"] < 8)
                    self.assertLess(case["last"] - case["first"], 1)
                if float(k) >= 0 and r["truth"] is None:
                    self.assertIsNone(case["value"])

    def test_profiles(self):
        d = json.loads((HERE / "Camara386.json").read_text())
        self.assertEqual(d["profiles"], compact_score(d["rows"]))
        self.assertEqual(d["drift"], sensitivity(d["rows"]))
        for f, v in d["profiles"].items():
            self.assertEqual((v["n"], v["positive"]), (16, 8))
            self.assertEqual(v["bytesFor40s"], int(f) * 40 * 30)
        for row in d["rows"]:
            if "drift" in row:
                above = [value for value in row["drift"].values() if value is not None]
                self.assertEqual(sorted(above, reverse=True), above)

    def test_pilot(self):
        d = json.loads((HERE / "Camara386.json").read_text())
        self.assertEqual(d["all"], score(d["rows"]))
        self.assertEqual((d["all"]["positive"], d["all"]["stopped"]), (16, 16))
        self.assertEqual(
            len(
                {
                    (r["amplitude"], r["ceiling"], r["t90"], r["double"], r["mbps"])
                    for r in d["rows"]
                }
            ),
            32,
        )
        self.assertTrue(
            all(
                r["maxOffsetMS"] <= 4 and r["late340"]["centerComplete"]
                for r in d["rows"]
            )
        )
        self.assertTrue(all(r["late340"]["t90"] is None for r in d["rows"]))


if __name__ == "__main__":
    unittest.main()
