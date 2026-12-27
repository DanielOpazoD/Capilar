"""Reglas de un único vídeo y vetos de la evaluación."""

import unittest

import numpy as np

from decision641 import MODES, combine
from ensayo642 import apply_swift_veto


class Rules(unittest.TestCase):
    def setUp(self):
        def ones(x):
            return np.full(8, x)

        self.clock = ones(5.0)
        self.previous = np.array([4.7, 7.95, 6.0, 5.0, np.nan, np.nan, np.nan, np.nan])
        self.g = {"worst": ones(3.0), "t": ones(5.0)}
        self.h = dict(
            **self.g,
            score=ones(5.0),
            ok=ones(True),
            minTime=ones(4.9),
            maxTime=ones(5.1),
            maxPost=ones(0.0),
            maxRest=ones(0.01),
            maxDef=ones(0.02),
            post8=ones(0.0),
            peak=ones(0.01),
            tail=ones(0.01),
        )
        self.d = {
            "valid": ones(True),
            "t": ones(5.0),
            "score": ones(5.5),
            "mixed": ones(-5.0),
            "prior": ones(5.0),
            "c": ones(5.0),
            "u": ones(4.0),
            "vote": ones(4.0),
        }

    def read(self):
        values = combine(self.previous, self.clock, self.g, self.g, self.h, self.d)
        self.assertEqual(tuple(values), MODES)
        return values

    def test_timing(self):
        self.d["t"][1] = 8.1
        self.d["t"][2] = 4.0
        self.d["t"][3] = np.nan
        times = self.read()["639T"]
        np.testing.assert_allclose(times[:4], [4.865, 7.95, 5.725, 5.0])
        self.assertTrue(np.isnan(times[4:]).all())

    def test_veto(self):
        self.h["t"][:2] = 8.08
        self.h["post8"][:2] = 0.6
        self.d["score"][0] = -0.4
        self.h["peak"][2] = 0.95
        self.d["mixed"][2] = 2
        self.d["score"][3] = -1.6
        self.h["score"][3] = -2.0
        for key, x in self.read().items():
            if key in ("636", "639T"):
                self.assertTrue(np.isfinite(x[:4]).all())
            else:
                np.testing.assert_array_equal(
                    np.isfinite(x[:4]), [False, True, False, False]
                )

    def test_limit(self):
        self.h["maxTime"][5] = 8.01
        self.clock[6] = np.nan
        self.d["t"][7] = 7.85
        self.g["t"][7] = 7.85
        self.h["t"][7] = 7.85
        for name, x in self.read().items():
            self.assertFalse(np.isfinite(x[5:]).any())
            self.assertEqual(np.isfinite(x[4]), name in MODES[3:])

    def test_optics(self):
        self.d["score"][4:] = 2
        self.h["maxRest"][5] = 0.03
        self.h["maxDef"][6] = 0.05
        self.h["ok"][7] = False
        result = self.read()
        np.testing.assert_array_equal(
            np.isfinite(result["641G"][4:]), [True, False, False, False]
        )
        self.assertTrue(np.isnan(result["641A"][4:]).all())

    def test_swift(self):
        report = {
            "decision": {
                "lector": "A",
                "balance": {"636": 10, "A": 12, "B": 11, "C": 10.1},
                "cambioErrorComun": dict.fromkeys(("636", "A", "B", "C"), 0.0),
                "elegibles": dict.fromkeys(("636", "A", "B", "C"), True),
                "vetos": {m: [] for m in ("636", "A", "B", "C")},
            }
        }
        data = {
            m: {"fpNuevo": int(m == "A"), "anticipaNueva": int(m == "B")}
            for m in ("636", "A", "B", "C")
        }
        apply_swift_veto(report, data)
        self.assertEqual(report["decision"]["lector"], "C")
        self.assertFalse(report["decision"]["elegibles"]["B"])


if __name__ == "__main__":
    unittest.main()
