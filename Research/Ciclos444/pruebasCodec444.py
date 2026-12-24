"""El contraste CRF debe proceder de las mismas 32 manos y los mismos RGB."""

import json
import unittest
from pathlib import Path

import codec444
from banco444 import GROUPS, ROOT

HERE = Path(__file__).resolve().parent


class Codec444(unittest.TestCase):
    def test_isolation(self):
        self.assertEqual(len(set(codec444.SEEDS)), 32)
        self.assertFalse(set(codec444.SEEDS).intersection(GROUPS["desarrollo"]))
        self.assertNotEqual(codec444.WORK.resolve(), ROOT.resolve())
        self.assertFalse(codec444.WORK.resolve().is_relative_to(ROOT.resolve()))

    def test_same_hands(self):
        result = json.loads((HERE / "Codec444.json").read_text())
        reference = {
            r["key"]: r
            for r in json.loads((HERE / "Pixeles444.json").read_text())["pairs"]
            if r["change"] == "detenida" and r["seed"] in codec444.SEEDS
        }
        pairs = result["pairs"]
        self.assertEqual(len(pairs), 64)
        self.assertEqual(len(result["proofs"]), 128)
        self.assertEqual(set(reference), {r["key"] for r in pairs})
        self.assertEqual(
            {p["key"] for p in result["proofs"]},
            {r[k] for k in ("key", "control") for r in pairs},
        )
        self.assertEqual(result["summary"], codec444.summarize(pairs))
        self.assertEqual(result["summary"]["equal28"], 10)
        for arm, neighbor in [("main", False), ("stress", True)]:
            selected = [r for r in pairs if r["neighbor"] == neighbor]
            self.assertEqual(result[arm], codec444.summarize(selected))
            self.assertEqual(set(codec444.SEEDS), {r["seed"] for r in selected})
        for r in pairs:
            expected = reference[r["key"]]
            self.assertEqual(r["control"], expected["control"])
            self.assertEqual(r["28"]["first"], expected["firstFrame"])
            self.assertEqual(r["crossFrame"], round(expected["T"] * 30))
            for level in ("18", "28"):
                x = r[level]
                self.assertTrue(0 <= x["stableY2"] <= 1)
                self.assertEqual(
                    x["throughT90"], x["first"] is None or x["first"] > r["crossFrame"]
                )


if __name__ == "__main__":
    unittest.main()
