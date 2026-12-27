"""El examen exige una inferencia sin etiquetas y métricas de seguridad pareadas."""

from unittest import TestCase, main
import json
from evaluar514 import ARCHIVE, blinded, METHODS
from politica514 import classify
from metricas514 import measures, criteria
from evidencia495 import META


class Decision(TestCase):
    def test_keep(self):
        for p in (dict(side=-1, t=6, at=9), dict(side=1, t=None, at=9.9)):
            self.assertEqual(classify({"496": p, "review": {"upgrade": False}})[0], p)

    def test_reattach(self):
        r = {
            "496": dict(side=-1, t=7.75, at=10),
            "origin": 2.1,
            "review": {"upgrade": True},
        }
        upgraded, _ = classify(r)
        self.assertEqual(upgraded, dict(side=1, t=None, at=12))
        self.assertEqual(classify(r, revision=False)[0], r["496"])

    def test_errors(self):
        def record(t, side, at=10, previous=None):
            p = dict(side=side, t=None if side == 1 else 7, at=at)
            return {
                "496": previous,
                "514": p,
                "start": 0,
                "case": "llega" if t else "nula",
                "seed": 12,
                "T": t,
            }

        rr = [
            record(None, 1),
            record(8.3, 1, 7.5),
            record(7.1, 1, 10, dict(side=-1, t=7.2, at=10)),
            record(8, -1),
            record(7.5, -1),
            record(8, 1),
        ]
        g = {"total": {k: measures(rr, k) for k in ("496", "514")}}
        g["objetivo"] = g["total"]
        m = g["total"]["514"]
        self.assertEqual(m["new_fp"], 2)
        self.assertEqual(m["new_alarma"], 1)
        self.assertEqual(m["new_corta"], 1)
        self.assertEqual(m["lostCorrect"], 1)
        gates = criteria(g)
        self.assertFalse(
            gates["falseLong"]
            or gates["short"]
            or gates["controls"]
            or gates["retains"]
        )

    def test_blind(self):
        rows = ARCHIVE.read_text().splitlines()
        self.assertEqual(len(rows), 432)
        for line in rows:
            r = json.loads(line)
            replaced = dict(r, **dict.fromkeys(META, "oculto"))
            q = blinded(replaced, r["neural"], r["seq"])
            self.assertFalse(set(q).intersection(META))
            for k in (*METHODS, "reason514", "first", "review"):
                self.assertEqual(q[k], r[k])


if __name__ == "__main__":
    main()
