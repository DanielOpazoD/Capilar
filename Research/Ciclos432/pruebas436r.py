import csv
import json
import unittest
from unittest.mock import patch

from confirmar436r import HERE, TABLE, verify
from politica436r import decide


class Revision(unittest.TestCase):
    def test_manifest(self):
        verify()

    def test_loss(self):
        v = {"t": 6.75, "side": -1, "at": 12}
        args = [
            {"valid": 1, "quality": 0.8},
            {},
            {"late": 0.1},
            {"lost": 0.9},
            {"before": 6.6},
            0.8,
            0.1,
        ]
        with patch("politica436r.candidate", return_value=6.6):
            self.assertEqual(decide(v, *args)[0], v)
            self.assertIsNone(decide(None, *args)[0])

    def test_corroboration(self):
        v = {"t": 6.75, "side": -1, "at": 12}
        args = [
            {"valid": 1},
            {},
            {"late": 0.1},
            {"lost": 0.01},
            {"before": 6.6},
            0.8,
            0.1,
        ]
        with patch("politica436r.candidate", return_value=6.8):
            self.assertEqual(decide(v, *args)[0], v)
        with patch("politica436r.candidate", return_value=6.65):
            self.assertAlmostEqual(decide(v, *args)[0]["t"], 6.6375)

    def test_diagnostic(self):
        d = json.loads((HERE / "Limites436.json").read_text())
        for q in [d["all"], *d["crf"].values(), *d["band"].values()]:
            self.assertEqual(
                q["n"], sum(q.get(k, 0) for k in ("abstain", "error", "correct"))
            )
            self.assertEqual(
                q["any"],
                sum(q.get(k + "_any", 0) for k in ("abstain", "error", "correct")),
            )

    @unittest.skipUnless(TABLE.exists(), "Sin tablas de confirmación")
    def test_report(self):
        with TABLE.open() as f:
            rr = list(csv.DictReader(f))
        report = json.loads((HERE / "Resultados436R.json").read_text())
        self.assertEqual(len(rr), 960)
        self.assertEqual(len({r["sha"] for r in rr}), report["unique"])
        self.assertEqual(len({r["seed"] for r in rr}), 48)
        self.assertEqual(sum(not r["T"] for r in rr), 576)
        for r in rr:
            if r["prev430_side"]:
                self.assertEqual(r["prev430_side"], r["final_side"])
            if r["final_t"]:
                self.assertTrue(0 < float(r["final_t"]) < 8)
        for k in ["primario", "prev430", "final"]:
            selected = [r for r in rr if 6 <= float(r["T"] or 0) < 8 and r[k + "_t"]]
            good = [
                r
                for r in selected
                if r[k + "_side"] == "-1"
                and abs(float(r[k + "_t"]) - float(r["T"])) < 0.5
                and float(r[k + "_at"]) + 1e-7 >= float(r["start"]) + float(r["T"])
            ]
            self.assertEqual(len(good), report["both"]["target"][k]["joint"])
            self.assertEqual(
                sum(not r["T"] and bool(r[k + "_side"]) for r in rr),
                report["both"]["all"][k]["controlFP"],
            )
