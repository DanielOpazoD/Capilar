"""Contratos de los relojes, la abstención y la selección cerrada."""

import unittest

import numpy as np

from confirmar650 import replicate
from decision648 import MODES, decide


class Choices(unittest.TestCase):
    def setUp(self):
        def vectors(**values):
            return {k: np.full(4, v, dtype=float) for k, v in values.items()}

        self.base = np.array([np.nan, 4.0, np.nan, np.nan])
        self.prev = np.array([np.nan, 3.95, 4.0, np.nan])
        self.h = vectors(t=4.2, peak=0.1)
        self.k = vectors(
            t=4.1,
            dt=0.05,
            minT=4,
            maxT=4.2,
            maxPost=0.01,
            peak=0.012,
            maxRest=0.04,
            maxDef=0.06,
            worst=4,
            score=9,
            gap=0.02,
            mix=-2,
        )
        self.d = vectors(t=4.0, score=5, mixed=-5, vote=5, c=3, u=3)
        self.alt = vectors(confianza=5, t=4)
        self.alt["amplia"] = np.zeros(4, dtype=bool)
        self.j = vectors(t=4.2, vote=12, score=5, rival=5)
        self.ok = np.array([True, True, True, False])

    def compute(self):
        return decide(
            self.h, self.k, self.d, self.prev, self.base, self.alt, self.j, self.ok
        )

    def test_abstention(self):
        response = self.compute()
        self.assertEqual(tuple(response), MODES)
        for mode in MODES[3:]:
            np.testing.assert_allclose(response[mode], [4.1, 4.09, np.nan, np.nan])
        np.testing.assert_array_equal(response["641S"], self.base)
        np.testing.assert_allclose(response["647T"], [np.nan, 4.09, np.nan, np.nan])

    def test_time(self):
        self.j["t"][:] = 8.01
        for k, v in self.compute().items():
            np.testing.assert_array_equal(v, self.base)
        self.j["t"][1] = 5.2
        self.assertAlmostEqual(self.compute()["647T"][1], 4.18)

    def test_disagreement(self):
        self.k["peak"][:] = 0.99
        self.k["score"][:] = -5
        self.k["mix"][:] = 4
        self.k["gap"][:] = 0.14
        self.j["score"][:] = -1
        self.j["vote"][:] = -2
        result = self.compute()
        for mode in ("648A", "648V"):
            self.assertTrue(np.isnan(result[mode]).all())
        self.assertTrue(np.isfinite(result["648S"][1]))

    def test_preference(self):
        def vote(scores, selected, *blocked):
            return {
                "lector": selected,
                "balance": scores,
                "elegibles": {m: m not in blocked for m in scores},
                "cambioErrorComun": dict.fromkeys(scores, 0.0),
            }

        first = vote({"641S": 0, "A": 3, "B": 2, "C": 6}, "A", "C")
        second = vote({"641S": 0, "B": 5, "A": 1}, "B")
        self.assertEqual(replicate(first, second)["lector"], "A")
        second["elegibles"]["A"] = False
        self.assertEqual(replicate(first, second)["lector"], "B")
        second["elegibles"]["B"] = False
        self.assertEqual(replicate(first, second)["lector"], "641S")
        with self.assertRaises(ValueError):
            replicate(first, first)


if __name__ == "__main__":
    unittest.main()
