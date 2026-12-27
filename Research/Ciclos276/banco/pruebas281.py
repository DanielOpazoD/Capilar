"""Verificar la unidad de comparación y los denominadores de la réplica."""

import unittest

from etapas281 import CUTS, by_hand


def records(states, seed=1, maximum=0.895):
    return [
        {
            "seed": seed,
            "group": "estres",
            "slot": 2 * i,
            "t90": 7.0,
            "maxOnGrid": maximum,
            "at": dict.fromkeys(CUTS, s),
        }
        for i, s in enumerate(states)
    ]


class ByHand(unittest.TestCase):
    def test_four_pairs_are_one_hand(self):
        rows = records(["persistent"] * 4) + records(
            ["features"] * 4, seed=2, maximum=0.85
        )
        groups = by_hand(rows[::-1])
        self.assertEqual(groups["all"]["hands"], 2)
        self.assertEqual(groups["actual89to90"]["hands"], 1)
        at = groups["all"]["at"]["0.0"]
        self.assertEqual(at["persistentIn0to4Arms"], [1, 0, 0, 0, 1])
        self.assertEqual(at["differentPixelsIn0to4Arms"], [0, 0, 0, 0, 2])

    def test_missing_profile_does_not_erase_pixels(self):
        rows = records(["persistent", "codec", "unavailable", "persistent"])
        at = by_hand(rows)["all"]["at"]["1.0"]
        self.assertEqual(at["unavailable"], 1)
        self.assertEqual(at["differentPixelsIn0to4Arms"], [0, 0, 0, 1, 0])
        self.assertEqual(sum(at["persistentIn0to4Arms"]), 0)

    def test_perturbed_vs_clean(self):
        rows = records(["persistent", "transient", "codec", "features"]) + records(
            ["rgb", "persistent", "features", "persistent"], seed=2
        )
        at = by_hand(rows)["all"]["at"]["0.5"]
        self.assertEqual(at["onlyCleanPersistent"], 1)
        self.assertEqual(at["onlyPerturbedPersistent"], 1)
        self.assertEqual(at["persistentIn0to4Arms"], [0, 1, 1, 0, 0])

    def test_missing_arm_and_mixed_curves_rejected(self):
        rows = records(["persistent"] * 4)
        with self.assertRaises(AssertionError):
            by_hand(rows[1:])
        with self.assertRaises(AssertionError):
            by_hand([*rows[:3], dict(rows[3], t90=6.5)])


if __name__ == "__main__":
    unittest.main()
