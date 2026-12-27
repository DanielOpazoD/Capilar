"""Ejemplos ficticios con fecha de anuncio y fecha estimada distintas."""

import json
import unittest

from revisar import audit


def sample(seed, arm="prueba", t=6.5):
    return [
        dict(
            seed=seed,
            arm=arm,
            slot=i,
            key=f"{seed}-{i}",
            T=y,
            mode="brillo" if i == 8 else "optico" if i == 9 else "ejemplo",
            camera="c1",
            glove=False,
            start=2.0,
            base=None,
            online=None,
            event=None,
            reason="sin contraste",
        )
        for i, y in enumerate((2.0, None, t, None, None, None, 2.0, t, None, None))
    ]


def emit(t, at=11.9):
    return dict(t90=t, at=at, onset=2.0)


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a = sample(1)
        b = sample(2, "testigo", 5.0)
        a[0].update(base=emit(2), event=emit(1.5), online=emit(2.0, 3.9))
        a[6].update(base=emit(2), event=emit(2.0), online=emit(2.0, 4.0))
        a[2].update(base=emit(6.5), event=emit(6.7), online=emit(6.7, 9.0))
        a[7].update(base=None, event=emit(6.5), online=emit(6.5))
        a[8].update(base=emit(4.0), event=emit(4.0), online=emit(4.0, 7.0))
        a[9].update(online=emit(4.0, 5.0))
        b[0].update(event=emit(2.0, 3.0), online=emit(2.0, 4.2))
        b[1].update(base=emit(2.0))
        b[3].update(event=emit(1.0))
        b[7].update(online=emit(5.0, 12.1))
        cls.report = audit(a + b, expected=1)
        json.dumps(cls.report, allow_nan=False)

    def test_total(self):
        a = self.report["global"]["all"]
        self.assertEqual(a["82B"]["hit"], 3)
        self.assertEqual(a["83"]["hit"], 3)
        self.assertEqual(a["83"]["valid"], 4)
        self.assertEqual(a["online"]["valid"], 5)
        self.assertEqual(a["online"]["hit"], 5)
        self.assertEqual(a["delta"]["coverage"], 0.125)
        self.assertEqual(a["onlineComparison"]["delta"]["coverage"], 0.25)
        self.assertAlmostEqual(a["onlineComparison"]["ci"]["mae"][0], 0.04)

    def test_pairs(self):
        a = self.report["global"]["paired"]["total"]
        self.assertEqual(a["n"], 4)
        self.assertEqual(a["82B"]["bothHit"], 1)
        self.assertEqual(a["83"]["bothHit"], 1)
        self.assertEqual(a["online"]["bothHit"], 1)
        self.assertEqual(a["83"]["stableHit"], 0)
        self.assertEqual(a["ci"]["bothHitRate"], [0.0, 0.0])
        self.assertEqual(a["onlineComparison"]["gains"], 1)
        for k in ("83", "online"):
            v = self.report["gainLoss"]["total"][k]["pairs"]
            self.assertEqual(v["ci"]["gainRate"], [0.25, 0.25])
            self.assertEqual(v["ci"]["lossRate"], [0.25, 0.25])

    def test_distinct(self):
        a = self.report
        self.assertEqual(a["sharedFPs"], ["1-8"])
        self.assertEqual(a["newFPs"], ["2-0", "2-3"])
        self.assertEqual(a["onlineNewFPs"], ["1-0", "1-9"])
        self.assertEqual(a["risk"]["onlineOnly"], ["1-0", "1-9"])
        self.assertEqual(a["risk"]["sharedAll"], ["1-8"])
        self.assertEqual(a["risk"]["83"]["underestimatedByHalfSecond"], 1)
        self.assertEqual(a["risk"]["online"]["clockBeyondObservation"], 2)
        self.assertEqual(a["risk"]["online"]["hands"]["counts"]["anyFP"], 1)
        self.assertEqual(a["risk"]["online"]["firstAfter10"], 1)

    def test_cumulative(self):
        a = self.report["risk"]["online"]
        self.assertEqual(len(a["cumulative"]), 40)
        self.assertEqual(a["cumulative"][7]["early"], 1)
        self.assertEqual(a["cumulative"][7]["hit"], 1)
        self.assertEqual(a["cumulative"][11]["false_control"], 1)
        self.assertEqual(a["cumulative"][-1]["false_control"], 2)
        self.assertEqual(a["cumulative"][-1]["emitted"], 7)
        self.assertAlmostEqual(a["leadWhenEarly"]["maximum"], 0.1)
        self.assertEqual(a["absErrorWhenEarly"]["maximum"], 0)

    def test_reasons(self):
        a = self.report["reason"]["online"]
        self.assertEqual(a["abstentions"], 12)
        self.assertEqual(a["crossings"], {"sin contraste": 2})
        self.assertEqual(a["controls"], {"sin contraste": 10})

    def test_reject(self):
        with self.assertRaises(ValueError):
            audit(sample(1), expected=48)
        a = sample(1)
        a[2]["online"] = emit(float("nan"))
        with self.assertRaises(ValueError):
            audit(a)


if __name__ == "__main__":
    unittest.main()
