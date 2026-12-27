"""Pruebas de contrato para el lector de investigación."""

import json
from types import MappingProxyType
import unittest
from rutas502 import HERE
from politica502 import classify
from metricas502 import mark, target
from desarrollo500 import audit
import lector502


def eligible():
    return {
        "496": None,
        "valid": True,
        "tracked": True,
        "origin": 1.5,
        "local": {"observed8": 0.11},
        "neural": {"event": 0.9, "late": 0.7, "point": 8.15, "errorEvent": 0.8},
        "risk": {"event": 0.95},
        "residual": {"side": 1},
        "dual": {"point": 7.9},
    }


class Tests(unittest.TestCase):
    def test_frozen(self):
        lector502.verify(True)
        m = audit()
        a, b = map(set, (m["seeds"]["entrena"], m["seeds"]["verifica"]))
        self.assertEqual((len(a), len(b), len(a & b)), (182, 42, 0))
        self.assertLess(max(a | b), 31049001)

    def test_keeps_t0(self):
        r = eligible()
        q = classify(MappingProxyType(r))[0]
        self.assertEqual(q, dict(side=1, t=None, at=11.4))
        r.update(origin=10.5)
        p = classify(r)[0]
        self.assertAlmostEqual(p["at"] - q["at"], 9)
        self.assertIsNone(p["t"])

    def test_unsafe(self):
        for name, key, value in [
            (None, "tracked", False),
            (None, "valid", False),
            ("risk", "event", 0.84),
            ("neural", "event", 0.84),
            ("neural", "errorEvent", 0.74),
            ("neural", "point", 7.8),
        ]:
            r = eligible()
            (r[name] if name else r)[key] = value
            self.assertIsNone(classify(r)[0], key)

    def test_no_region(self):
        r = eligible()
        r["residual"] = dict(side=None, reason="óptica incierta")
        self.assertIsNone(classify(r)[0])

    def test_boundary(self):
        p = classify(eligible())[0]
        r = dict(start=1.5, T=8)
        self.assertEqual(mark(r, p)["correctLong"], 1)
        r["T"] = 8 - 1 / 30
        self.assertEqual(mark(r, p)["wrong"], 1)
        self.assertFalse(target(r))
        r["T"] = 8.5
        self.assertTrue(target(r))
        r["T"] += 1 / 30
        self.assertFalse(target(r))
        self.assertEqual(mark(r, dict(p, at=9))["fp"], 1)
        for case in ("detenida", "nula"):
            self.assertEqual(mark(dict(r, T=None, case=case), p)["fp"], 1)

    def test_half(self):
        r = dict(T=7.5, start=0)
        self.assertEqual(mark(r, dict(side=-1, t=7, at=9.9))["hit"], 0)
        self.assertEqual(mark(r, dict(side=-1, t=7.01, at=9.9))["hit"], 1)

    def test_existing(self):
        r = eligible()
        r["496"] = dict(t=7.65, side=-1, at=11)
        self.assertEqual(classify(r)[0]["side"], 1)
        self.assertEqual(classify(dict(r, tracked=False))[0], r["496"])
        self.assertEqual(classify(r, correct=False)[0], r["496"])

    def test_safety_identity(self):
        from evaluar502 import ARCHIVE, check, blinded, METHODS

        data = list(map(json.loads, ARCHIVE.read_text().splitlines()))
        check(data)
        for r in data:
            dummy = dict(
                r,
                seed=-1000,
                T=12,
                start=0,
                tag=None,
                case=None,
                sha=None,
                key=None,
                limit=1,
                crf=-1,
                glove=False,
                neighbor=False,
                family=None,
                light=None,
                contrast=0,
                motion=False,
            )
            q = blinded(dummy, r["neural"])
            self.assertTrue(all(q[k] == r[k] for k in METHODS))

    def test_counts(self):
        from evaluar502 import ARCHIVE
        from metricas502 import criteria, overview, groups

        data = list(map(json.loads, ARCHIVE.read_text().splitlines()))
        m = json.loads((HERE / "Resultados502.json").read_text())
        for group, v in groups(data).items():
            for k in ("496", "502"):
                self.assertEqual(overview(v, k), m["groups"][group][k])
        self.assertEqual(m["passed"], all(criteria(m["groups"]).values()))


if __name__ == "__main__":
    unittest.main()
