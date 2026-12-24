"""Pruebas del freno 518 y auditoría descriptiva de cuatro históricos."""

import json
import statistics as st
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Ciclos510"))
from revision513 import predict as review513

from comun518 import CLOCKS, INPUTS, predict

BANKS = {i: ROOT / f"Ciclos{i - 4}/Evaluacion{i}.jsonl" for i in (496, 502, 508, 514)}


def row():
    return {
        "valid": 1,
        "tracked": True,
        "clock": {"point": 8.10},
        "boundary": {"point": 7.95},
        "dual": {"event": 0.9, "point": 8.0, "pointSD": 0.13, "beforeSD": 0.10},
        "risk": {"event": 0.93},
        "local": {
            "observed8": 0.11,
            "crossing": 8.25,
            "forecast": 8.35,
            "end": 0.08,
            "advanced": True,
        },
    } | {"496": {"side": -1, "t": 7.7}}


class Common(unittest.TestCase):
    def test_conservar_cifra(self):
        r = row()
        before = json.dumps(r)
        out = predict(r)
        self.assertFalse(out["upgrade"])
        self.assertFalse(out["veto"])
        self.assertTrue(out["evidence"]["candidate"])
        self.assertEqual(out["evidence"]["median"], 8)
        self.assertEqual(before, json.dumps(r))
        for base in (None, {"side": 1, "t": None}, {"side": -1, "t": 7.1}):
            self.assertFalse(predict({**r, "496": base})["evidence"]["candidate"])

    def test_desacuerdo(self):
        r = row()
        for key in CLOCKS:
            r[key]["point"] = 7.999
        self.assertTrue(review513(r)["upgrade"])
        out = predict(r)
        self.assertTrue(out["veto"])
        self.assertTrue(out["evidence"]["localLate"])
        self.assertFalse(out["evidence"]["candidate"])
        self.assertFalse(out["upgrade"])
        self.assertTrue(predict({**r, "496": None})["veto"])
        r["clock"]["point"] = 8.0
        self.assertFalse(predict(r)["veto"])
        self.assertFalse(predict(r)["evidence"]["candidate"])

    def test_fallos(self):
        for r in (None, {}, dict(row(), tracked=False), dict(row(), clock=None)):
            self.assertTrue(predict(r)["veto"])
        for v in (-1, None, True, "8", float("inf"), float("nan")):
            o = predict(dict(row(), dual={"point": v}))
            self.assertTrue(o["veto"])
            json.dumps(o, allow_nan=False)


def pearson(x, y):
    # statistics.correlation exige Python 3.10. macOS aún ofrece 3.9.
    mx, my = st.fmean(x), st.fmean(y)
    return st.fmean((a - mx) * (b - my) for a, b in zip(x, y)) / (
        st.pstdev(x) * st.pstdev(y)
    )


def report(n, rows):
    short = [r for r in rows if (r["496"] or {}).get("side") == -1]
    old = [r for r in rows if review513(r)["upgrade"]]
    diag = [r for r in rows if predict(r)["evidence"]["candidate"]]
    band = [
        r for r in rows if r["valid"] and r["tracked"] and 7 <= (r["T"] or 0) <= 8.5
    ]
    points = [[r[k]["point"] for k in CLOCKS] for r in band]
    errors = list(zip(*([v - r["T"] for v in p] for p, r in zip(points, band))))
    tight = [(p, r) for p, r in zip(points, band) if st.pstdev(p) < 0.15]
    early = [r for p, r in tight if max(p) < 8]
    late = [r for p, r in tight if min(p) >= 8]

    def counts(group):
        return [
            sum((r["T"] or 0) >= 8 for r in group),
            sum(r["T"] is not None and r["T"] < 8 for r in group),
            sum(r["T"] is None for r in group),
        ]

    print(
        n,
        len(rows),
        len({r["seed"] for r in rows}),
        "cifras",
        counts(short),
        "513",
        counts(old),
        "candidatas",
        counts(diag),
        "manos",
        len({r["seed"] for r in diag}),
    )
    print(
        "banda",
        len(band),
        len(tight),
        counts(early),
        counts(late),
        [round(pearson(errors[a], errors[b]), 3) for a, b in ((0, 1), (0, 2), (1, 2))],
    )
    print(
        "medianas",
        [
            counts([r for r in old if predict(r)["evidence"]["median"] >= v])
            for v in (7.9, 7.95, 8, 8.05, 8.1)
        ],
    )
    vetoed = [r for r in old if predict(r)["veto"]]
    print("vetos sobre 513", counts(vetoed))
    return [counts(old), counts(diag), len(early), len(late), counts(vetoed)]


@unittest.skipUnless(all(p.is_file() for p in BANKS.values()), "faltan históricos")
class Historical(unittest.TestCase):
    def test_bancos(self):
        total = []
        for n, path in BANKS.items():
            with path.open() as f:
                rows = list(map(json.loads, f))
            for r in rows:
                out = predict(r)
                self.assertFalse(out["upgrade"])
                self.assertEqual(out, predict({k: r[k] for k in INPUTS}))
                if n == 514 and not r["496"] and (r["514"] or {}).get("side") == 1:
                    self.assertFalse(out["veto"])
            report(n, rows)
            total.extend(rows)
        self.assertEqual(
            report("todos", total), [[7, 1, 0], [3, 0, 0], 143, 102, [4, 1, 0]]
        )


if __name__ == "__main__":
    unittest.main()
