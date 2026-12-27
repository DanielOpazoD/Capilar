"""Pruebas autocontenidas. No se leen perfiles ni resultados del proyecto."""

import json
import unittest

from pares import audit, bootstrap, validate


def sample(seed, arm="prueba", slow=6.5):
    return [
        dict(
            seed=seed,
            arm=arm,
            slot=i,
            key=f"{seed}-{i}",
            T=t,
            mode="brillo" if i == 8 else "optico" if i == 9 else "ejemplo",
            camera="c1",
            glove=False,
            start=2.0,
            base=None,
            event=None,
        )
        for i, t in enumerate(
            (2.0, None, slow, None, None, None, 2.0, slow, None, None)
        )
    ]


def emit(t, at=11.9):
    return dict(t90=t, at=at, onset=2.0)


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a = sample(3)
        b = sample(9, "testigo", 5.0)
        for i in (0, 2, 6, 7):
            a[i]["base"] = emit(a[i]["T"])
            a[i]["event"] = emit(a[i]["T"])
        a[6]["event"] = emit(2.5)
        a[2]["base"] = None
        a[2]["event"] = emit(6.7)
        a[8]["base"] = emit(4.0)
        a[9]["event"] = emit(4.0)
        b[0]["event"] = emit(2.0, 3.9)
        b[7]["event"] = emit(5.0, 7.0)
        cls.res = audit(a + b)
        json.dumps(cls.res, allow_nan=False)

    def test_paired(self):
        p = self.res["global"]["paired"]
        t = p["total"]
        s = p["slow"]
        self.assertEqual(t["n"], 4)
        self.assertEqual(s["n"], 1)
        self.assertEqual(s["81"]["bothHit"], 0)
        self.assertEqual(s["82"]["bothHit"], 1)
        self.assertEqual(s["82"]["stableHit"], 0)
        self.assertEqual(s["82"]["shift"], 1)
        self.assertAlmostEqual(s["82"]["signedMean"], 0.2)
        self.assertEqual(s["ci"]["bothHitRate"], [1.0, 1.0])
        self.assertEqual(t["gainKeys"], ["3-2"])
        self.assertEqual(t["lossKeys"], ["3-0"])
        self.assertEqual(t["82"]["lostWhenRemoved"], 1)
        self.assertEqual(t["82"]["gainedWhenRemoved"], 1)
        self.assertEqual(t["delta"]["bothHitRate"], 0)
        self.assertEqual(t["ci"]["bothHitRate"], [0.0, 0.0])
        self.assertEqual(p["long"]["n"], 2)

    def test_counts(self):
        a = self.res["global"]["all"]
        self.assertEqual(a["81"]["hit"], 3)
        self.assertEqual(a["82"]["valid"], 5)
        self.assertEqual(a["82"]["hit"], 4)
        self.assertEqual(a["82"]["early"], 1)
        self.assertEqual(a["82"]["fp"], 2)
        self.assertEqual(a["82"]["false_control"], 1)
        self.assertEqual(a["82"]["precision"], 4 / 5)
        self.assertAlmostEqual(a["82"]["mae"], 0.14)
        self.assertAlmostEqual(a["ci"]["mae"][0], 0.14)
        self.assertEqual(a["delta"]["coverage"], 0.25)
        self.assertEqual(a["ci"]["coverage"], [0.25, 0.25])
        self.assertEqual(a["newfp"], 2)
        self.assertEqual(self.res["newFPs"], ["3-9", "9-0"])
        self.assertEqual(self.res["recoveredFPs"], ["3-8"])
        self.assertEqual(self.res["handsWithNewFP"], 2)
        self.assertEqual(self.res["newEarly"], ["9-0"])
        self.assertEqual(self.res["slots"]["8"]["81"]["fp"], 1)
        self.assertEqual(self.res["bands"]["6"]["82"]["valid"], 2)
        self.assertIsNone(self.res["bands"]["8"]["82"]["mae"])
        self.assertIsNone(self.res["testigo"]["paired"]["slow"]["ci"]["bothHitRate"])
        self.assertEqual(self.res["testigo"]["all"]["usableDraws"]["mae"], 0)

    def test_cluster(self):
        # Within each hand one gain and one loss always cancel.
        a = [("prueba", s, (1, v)) for s in range(3) for v in (-1, 1)]
        ci, n = bootstrap(a, ("change",), "pairs")
        self.assertEqual(ci["change"], [0.0, 0.0])
        self.assertEqual(n["change"], 10000)
        b = [("prueba", s, (1, v)) for s, v in enumerate((-1, 1))]
        ci, n = bootstrap(b, ("change",), "pairs")
        self.assertEqual(ci["change"], [-1.0, 1.0])

    def test_malformed(self):
        for setting in (
            {"arm": "wrong"},
            {"slot": 1},
            {"T": 2.1},
            {"start": 3.0},
            {"key": "1-1"},
            {"event": emit(float("nan"))},
        ):
            a = sample(1)
            a[0].update(setting)
            with self.assertRaises(ValueError):
                validate(a)
        with self.assertRaises(ValueError):
            validate(sample(3)[:-1])


if __name__ == "__main__":
    unittest.main()
