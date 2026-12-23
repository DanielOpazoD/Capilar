"""Pruebas portátiles de 406i con NumPy. La integración audiovisual es opcional."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from analizar406i import report
from comparar406i import (
    DIRECT,
    HERE,
    compare,
    inspect,
    intervals,
    simplify162,
    unpaired,
    validate,
)
from fase406i import summary, wide


def sample():
    return {
        "schema": DIRECT,
        "pairs": 360,
        "dropped": 0,
        "skipped": 0,
        "gaps": 0,
        "windowMS": 250,
        "bins": [
            {
                "block": b,
                "zone": z,
                "count": 7,
                "cameraDelta": [0.13, 0.0, 0.0],
                "movieDelta": [0.01, 0.0, 0.0],
                "meanAbsoluteLoss": [0.12, 0, 0],
            }
            for b in range(1, 48)
            for z in range(1, 14)
        ],
    }


class Calibration(unittest.TestCase):
    def test_accounting(self):
        obj = sample()
        out = compare(obj, 2.0)
        self.assertIsNone(out["t90"])
        for band in out["bands"].values():
            self.assertEqual(band["used"], 3)
            self.assertEqual(band["cells"], 39)
            self.assertTrue(band["complete"])
            self.assertAlmostEqual(band["meanAbsoluteDifference"], 0.12)
            self.assertEqual(band["nearZero"], 3)

    def test_envelope(self):
        for start in [0.1, 1.85, 2.0, 2.5, 4.3]:
            for err in [0, 0.033, 0.1, 0.2]:
                if err > start:
                    continue
                ids = intervals(start, 7, 8.5, err)
                for k in ids:
                    self.assertGreaterEqual(k / 4 - 0.275 - 0.004, start + 7 + err)
                    self.assertLessEqual((k + 1) / 4 + 0.004, start + 8.5 - err)
        self.assertEqual(intervals(2, 8.5, 9.9, 1 / 30), [44, 45, 46])
        self.assertEqual(intervals(68 / 30, 8.5, 9.9, 1 / 30), [45, 46, 47])
        for start, err in ((1, -0.1), (0.01, 0.03), (40, 0), (np.nan, 0), (0, np.inf)):
            with self.assertRaises(ValueError):
                intervals(start, 7, 8.5, err)

    def test_absent(self):
        obj = sample()
        for x in (38.0, 4.0):
            out = compare(obj, x)
            self.assertFalse(out["bands"]["8.5"]["complete"])
            self.assertNotIn("movieMedian", out["bands"]["8.5"])

    def test_missing_center_or_quorum(self):
        obj = sample()
        obj["bins"] = [r for r in obj["bins"] if r["zone"] != 7]
        self.assertEqual(compare(obj, 2.0)["bands"]["8.5"]["used"], 0)
        obj = sample()
        obj["bins"] = [r for r in obj["bins"] if 2 <= r["zone"] <= 7]
        self.assertEqual(compare(obj, 2.0)["bands"]["8.5"]["used"], 0)

    def test_dropout(self):
        obj = sample()
        obj["skipped"] = 1
        obj["bins"] = [r for r in obj["bins"] if r["block"] != 44]
        out = compare(obj, 2.0)
        self.assertTrue(out["interruptions"])
        self.assertEqual(out["bands"]["8.5"]["used"], 2)
        self.assertFalse(out["bands"]["8.5"]["complete"])

    def test_wrong_input(self):
        for key, v in [
            ("schema", "capilar-direct-328"),
            ("pairs", True),
            ("pairs", 30),
            ("windowMS", 249),
            ("gaps", -1),
        ]:
            with self.assertRaises(ValueError):
                validate(dict(sample(), **{key: v}))
        for key, v in [
            ("block", 160),
            ("zone", 0),
            ("count", 2),
            ("cameraDelta", [np.nan, 0, 0]),
            ("meanAbsoluteLoss", [0.09, 0, 0]),
            ("movieDelta", [1, 2]),
        ]:
            obj = sample()
            obj["bins"][0][key] = v
            with self.assertRaises(ValueError):
                validate(obj)
        obj = sample()
        obj["bins"].append(obj["bins"][0])
        with self.assertRaises(ValueError):
            validate(obj)

    def test_duplicate_key(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "in.json"
            p.write_text('{"pairs":2,"pairs":3}')
            with self.assertRaisesRegex(ValueError, "duplicados"):
                inspect(p, 2)
            p.write_text(json.dumps(sample()))
            self.assertEqual(inspect(p, 2), compare(sample(), 2))

    def test_unpaired(self):
        a = unpaired(np.arange(120) / 30, 1.5, 1 / 30)
        self.assertEqual(a["pairedFrames"], 0)
        self.assertFalse(a["supportedThrough8_5"])
        a = unpaired(np.arange(360) / 30, 1.5, 1 / 30)
        self.assertTrue(a["supportedThrough9_9"])
        self.assertIsNone(a["t90"])
        for times in ([0.0], [0.0, 0.0], [0.0, np.nan]):
            with self.assertRaises(ValueError):
                unpaired(times, 0.0, 0.0)

    def test_synchrony_and_gaps(self):
        frames = np.full((2, 32, 256, 144, 3), 100 * 225, dtype=np.uint16)
        ta = np.rint(1.0e6 * np.arange(32) / 30).astype(int)
        obj = {
            "directUS": ta,
            "decodedUS": ta + 4001,
            "skipped": 0,
            "dropped": 0,
            "gaps": 0,
        }
        with self.assertRaises(ValueError):
            simplify162(obj, frames)
        obj["decodedUS"] = ta + 4000
        data = simplify162(obj, frames)
        self.assertTrue(data["bins"])
        ta[16:] += 200000
        obj.update(decodedUS=ta.copy(), gaps=1)
        frames[:, 16:, :, :, 0] += 20 * 225
        data = simplify162(obj, frames)
        self.assertTrue(data["bins"])
        self.assertTrue(all(b["cameraDelta"][0] == 0.0 for b in data["bins"]))

    def test_wide(self):
        values = np.tile((np.arange(300) / 30)[:, None], (1, 13))
        self.assertAlmostEqual(wide(values), 0.25)
        values[:, 0] = -100.0
        self.assertAlmostEqual(wide(values), 0.25)
        with self.assertRaises(ValueError):
            wide(values[:-1])

    def test_recount(self):
        first = json.loads((HERE / "Fantoma406i.json").read_text())
        self.assertEqual(first, report(first["rows"]))
        self.assertEqual(first["all"]["frames"], 23040)
        self.assertEqual(first["all"]["pairs"], 32)
        self.assertEqual(
            len(
                {
                    (r["double"], r["t90"], r["amplitude"], r["ceiling"])
                    for r in first["rows"]
                }
            ),
            32,
        )
        self.assertEqual(
            len(
                {
                    (r["double"], r["t90"], r["amplitude"], r["ceiling"], r["mbps"])
                    for r in first["rows"]
                }
            ),
            64,
        )

    def test_phase(self):
        second = json.loads((HERE / "Fase406i.json").read_text())
        self.assertEqual(second["all"], summary(second["rows"]))
        self.assertTrue(
            all(
                row["base"]["direct"]["wide"] == row["shift"]["direct"]["wide"]
                for row in second["rows"]
            )
        )


if __name__ == "__main__":
    unittest.main()
