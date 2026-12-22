"""Controles portátiles. Se ejecutan con NumPy, sin pesos, imágenes ni datos personales."""

import copy
import unittest

from evaluar340 import MODELS, classify, main, read
from ventanas340 import summarize, validate


def sample(t=7.9, side=-1, truth=7.9, emission=10):
    return {
        "T": str(truth),
        "start": "1",
        "334R_t90": str(t),
        "334R_at": str(emission),
        "334R_lo": "7.2",
        "334R_hi": "8.6",
        "side334R": str(side),
    }


class Boundaries(unittest.TestCase):
    def test_decision(self):
        self.assertEqual(classify(sample(), "334R")["joint"], 1)
        self.assertEqual(classify(sample(side=0), "334R")["joint"], 0)
        self.assertEqual(classify(sample(t=8, truth=8, side=1), "334R")["joint"], 1)
        self.assertEqual(classify(sample(t=8, truth=8.5, side=1), "334R")["hit"], 0)
        self.assertEqual(classify(sample(truth=8), "334R")["under"], 1)
        self.assertEqual(classify(sample(t=8.1, side=1), "334R")["over"], 1)
        self.assertEqual(classify(sample(truth=""), "334R")["controlFP"], 1)
        self.assertEqual(classify(sample(emission=8.899), "334R")["early"], 1)
        self.assertEqual(classify(sample(emission=8.9), "334R")["joint"], 1)
        self.assertEqual(classify(sample(t=""), "334R"), {"active": 1, "slow": 0})

    def test_calibration(self):
        z = {
            "schema": "capilar-calibration-340",
            "pairs": 30,
            "windowMS": 250,
            "bins": [
                {
                    "block": 2,
                    "count": 5,
                    "zone": 7,
                    "cameraDelta": [1, 2, 0],
                    "movieDelta": [1, -1, 0],
                    "meanAbsoluteLoss": [0, 3, 0],
                }
            ],
        }
        self.assertEqual(summarize(z)["all"]["gain"], [1, -0.5, None])
        for key, value in (
            ("zone", 14),
            ("count", 2),
            ("movieDelta", [2, 1, 2]),
            ("cameraDelta", [0, float("nan"), 0]),
        ):
            a = copy.deepcopy(z)
            a["bins"][0][key] = value
            with self.assertRaises(ValueError):
                validate(a)
        z["bins"] *= 2
        with self.assertRaises(ValueError):
            validate(z)

    def test_bank(self):
        groups = main()["groups"]
        rows = read("Tomas340.csv")
        for s in {r["seed"] for r in rows}:
            films = [r for r in rows if r["seed"] == s]
            self.assertEqual(len(films), 17)
            self.assertEqual(len({r["T"] for r in films if r["T"]}), 1)
            for active in (True, False):
                a = [
                    r
                    for r in films
                    if bool(r["T"]) == active and float(r["contrast"]) == 1
                ]
                self.assertEqual(
                    len({r["raw"] for r in a if r["family"] == "origen"}), 1
                )
                self.assertEqual(
                    len({r["feed"] for r in a if r["family"] == "hill"}), 1
                )
        primary = groups["principal"]
        self.assertEqual(groups["total"]["8s"]["false"], 450)
        self.assertEqual(
            primary["8s"]["joint"],
            sum(
                float(r["T"]) >= 8 and float(r["T"]) < 8.5
                for r in rows
                if r["T"] and r["camera"] == "perfil" and float(r["contrast"]) == 1
            ),
        )
        self.assertEqual(primary["screen"]["active"]["n"], 100)
        self.assertEqual(primary["screen"]["control"]["n"], 150)
        for m in MODELS:
            for g in groups.values():
                z = g[m]
                self.assertLessEqual(z["joint"], z["hit"])
                self.assertLessEqual(z["hit"], z["valid"])
                self.assertEqual(z["false"], z["early"] + z["controlFP"])
                self.assertEqual(
                    z["correct"] + z["under"] + z["over"] + z["uncertain"], z["valid"]
                )
                self.assertEqual(
                    z["false"] - g["244"]["false"], z["newFP"] - z["removedFP"]
                )
                if "bands" in g:
                    self.assertEqual(z["joint"], sum(b[m]["joint"] for b in g["bands"]))


if __name__ == "__main__":
    unittest.main()
