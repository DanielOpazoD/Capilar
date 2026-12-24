"""Invariantes por toma y ensayo retrospectivo fijo en 496, 502 y 508."""

import json
import unittest
from pathlib import Path

from revision513 import INPUTS, SPREAD, _review, predict

BANKS = {
    i: Path(__file__).resolve().parents[1] / f"Ciclos{i - 4}/Evaluacion{i}.jsonl"
    for i in (496, 502, 508)
}


def row():
    return {
        "valid": 1,
        "tracked": True,
        "496": {"side": -1, "t": 7.5},
        "local": dict(
            observed8=0.11, crossing=8.45, forecast=8.4, end=0.09, advanced=True
        ),
        "dual": dict(event=0.81, point=7.75, pointSD=0.15, beforeSD=0.11),
        "risk": dict(event=0.95),
    }


class Revision(unittest.TestCase):
    def test_propuesta(self):
        r = row()
        before = json.dumps(r)
        out = predict(r)
        self.assertTrue(out["upgrade"])
        self.assertEqual(out["evidence"]["dispersion"], SPREAD)
        self.assertEqual(before, json.dumps(r))
        self.assertEqual(out, predict(dict(r, T=None, case="nula", seed=1, crf=28)))

    def test_no_abre_ni_cambia_avisos(self):
        for p in (
            None,
            {},
            dict(side=1, t=None),
            dict(side=-1, t=7.49),
            dict(side=-1, t=8),
            dict(side=-1, t=float("nan")),
        ):
            self.assertFalse(predict({**row(), "496": p})["upgrade"])

    def test_sin_datos(self):
        for name in INPUTS:
            r = row()
            del r[name]
            self.assertFalse(predict(r)["upgrade"])
        for name in ("dual", "local", "risk"):
            for k in row()[name]:
                for v in (None, float("nan"), float("inf"), "1"):
                    r = row()
                    r[name][k] = v
                    self.assertFalse(predict(r)["upgrade"])

    def test_deficit_y_llegada(self):
        for k, x in (
            ("observed8", 0.099),
            ("crossing", 7.99),
            ("forecast", 7.9),
            ("advanced", False),
            ("end", 0.101),
            ("crossing", 9.1),
        ):
            r = row()
            r["local"][k] = x
            self.assertFalse(predict(r)["upgrade"])

    def test_freno(self):
        for k, x in (
            ("pointSD", 0.151),
            ("beforeSD", 0.151),
            ("pointSD", -0.1),
            ("point", 7.49),
            ("event", 0.79),
        ):
            r = row()
            r["dual"][k] = x
            self.assertFalse(predict(r)["upgrade"])
        r = row()
        r["risk"]["event"] = 0.799
        self.assertFalse(predict(r)["upgrade"])


@unittest.skipUnless(
    all(f.exists() for f in BANKS.values()), "faltan históricos de investigación"
)
class Historicos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = []
        for j, path in BANKS.items():
            with path.open() as f:
                for line in f:
                    r = json.loads(line)
                    blind = {k: r[k] for k in INPUTS if k in r}
                    # Comparación exacta al quitar etiquetas, identidad y metadatos.
                    assert predict(r) == predict(blind)
                    res = _review(blind, spread=float("inf"))
                    if res["upgrade"]:
                        cls.rows.append(
                            (j, r["seed"], r["T"], res["evidence"]["dispersion"])
                        )

    def test_bancos_excluidos(self):
        # Sensibilidad del límite a la omisión de un banco, sin reajustar la regla óptica.
        for held, expected in [(496, 6), (502, 0), (508, 1)]:
            neg = {}
            for j, seed, t, sd in self.rows:
                if j != held and (t or 0) < 8:
                    neg[seed] = min(sd, neg.get(seed, sd))
            cap = max(x / 20 for x in range(6) if x / 20 < min(neg.values()))
            self.assertEqual(cap, SPREAD)
            picked = [r for r in self.rows if r[0] == held and r[-1] <= cap]
            self.assertEqual(len(picked), expected)
            self.assertEqual(len({r[1] for r in picked}), expected)
            self.assertTrue(all((r[2] or 0) >= 8 for r in picked))

    def test_sensibilidad(self):
        for limit, useful, errors in [
            (0.10, 0, 0),
            (0.125, 2, 0),
            (0.15, 7, 0),
            (0.175, 7, 0),
            (0.20, 8, 2),
            (0.25, 8, 3),
        ]:
            rows = [(t or 0) >= 8 for _, _, t, sd in self.rows if sd <= limit]
            self.assertEqual((sum(rows), len(rows) - sum(rows)), (useful, errors))


if __name__ == "__main__":
    unittest.main()
