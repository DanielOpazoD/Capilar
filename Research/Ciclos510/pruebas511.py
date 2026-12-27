"""El seguimiento, el reloj y la decisión de llegada tienen vetos separados."""

import unittest
from confirmar511 import review


def sample():
    return dict(
        valid=True,
        tracked=True,
        visible=dict(complete=True, supported=True),
        first=dict(
            time=8.34,
            confirmed=True,
            late=0.86,
            noise=0.012,
            event=0.95,
            reason="cierre",
        ),
        neural=dict(pointSD=0.13, beforeSD=0.14, event=0.91),
        dual=dict(event=0.94),
        risk=dict(event=0.91),
        residual=dict(rate=0.24, estimate=8.42),
        seq=dict(sustain=0.85, arrived=0.88, point=8.1, late=0.56),
    )


class Confirmation(unittest.TestCase):
    def test_late(self):
        a = review(sample())
        self.assertEqual(a["side"], 1)
        self.assertIsNone(a["t"])

    def test_pair(self):
        r = sample()
        r["neural"]["point"] = 8.1
        r["seq"]["late"] = 0.70
        r["first"]["late"] = 0.60
        self.assertEqual(review(r)["side"], 1)
        self.assertIsNone(review(r, network=False)["side"])
        r["residual"]["rate"] = 0.35
        self.assertIsNone(review(r)["side"])

    def test_control(self):
        r = sample()
        r["first"]["confirmed"] = False
        self.assertIsNone(review(r)["side"])
        self.assertEqual(review(r, holdout=False)["side"], 1)

    def test_conflict(self):
        r = sample()
        r["residual"]["rate"] = 0.31
        self.assertIsNone(review(r)["side"])
        self.assertEqual(review(r, kinetic=False)["side"], 1)

    def test_missing(self):
        r = sample()
        r["visible"]["complete"] = False
        self.assertEqual(review(r)["side"], 1)
        self.assertIsNone(review(r, partial=False)["side"])
        r["visible"]["supported"] = False
        self.assertIsNone(review(r)["side"])

    def test_early(self):
        r = sample()
        r.update(stability=dict(crossing=5.3), local=dict(end=0.01))
        r["first"].update(time=5.2, late=0.02)
        r["seq"].update(point=5.6, late=0.08)
        self.assertEqual(review(r)["t"], 5.2)
        r["seq"]["point"] = 6.3
        self.assertEqual(review(r)["t"], 5.2)
        r["seq"]["arrived"] = 0.1
        self.assertIsNone(review(r)["side"])


if __name__ == "__main__":
    unittest.main()
