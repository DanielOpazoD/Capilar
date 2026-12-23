"""Verifica pares406 con respuestas ficticias, sin abrir la evaluación."""

import json
import unittest

from banco406 import GROUPS, ROOT
from metricas406 import mark
from pares406 import HERE, READERS, answers, audit, codec


def fixture():
    rows = []
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            for meta in json.loads((ROOT / f"meta/{seed}.json").read_text()):
                r = {k: str(v) if v is not None else "" for k, v in meta.items()}
                r["tag"] = tag
                for k in READERS:
                    for suffix in ("_side", "_t", "_at"):
                        r[k + suffix] = ""
                rows.append(r)
    rows.reverse()
    return rows


class Tests(unittest.TestCase):
    def test_pairs(self):
        rows = fixture()
        physical = json.loads((HERE / "Pixeles406b.json").read_text())
        proof = json.loads((HERE / "Banco406b.json").read_text())["proof"]
        r = audit(rows, physical, proof, mark)
        self.assertTrue(r["coincidenTodos"])
        self.assertEqual(r["total"]["respuestas"]["final"]["abstencion"], 384)
        self.assertEqual(r["total"]["limites"]["pelicula"]["techoConCruce"], 376)
        self.assertEqual(r["total"]["limites"]["T90+0.5"]["techoConCruce"], 366)
        self.assertEqual(r["target"]["limites"]["8.00"]["techoConCruce"], 184)
        self.assertEqual(r["late"]["limites"]["8.00"]["techoConCruce"], 8)
        key = r["identicos"][0]["control"]
        row = next(x for x in rows if x["key"] == key)
        row.update(final_side="1", final_at="15")
        r = audit(rows, physical, proof, mark)
        self.assertFalse(r["coincidenTodos"])
        self.assertEqual(
            r["total"]["porPrimeraDiferencia"]["identicos"]["final"][
                "falsasEnDetenidas"
            ],
            1,
        )
        row["sha"] = "0" * 64
        with self.assertRaises(AssertionError):
            audit(rows, physical, proof, mark)

    def test_codec(self):
        rows = fixture()
        blank = codec(rows, mark)
        self.assertEqual(blank["n"], 480)
        self.assertEqual(blank["final"]["fp"]["neither"], 480)
        altered = next(r for r in rows if r["crf"] == "28" and not r["T"])
        altered.update(final_side="1", final_at="17")
        result = codec(rows, mark)
        self.assertEqual(result["final"]["fp"]["only28"], 1)
        self.assertEqual(result["final"]["fp"]["moreHands28"], 1)
        with self.assertRaises(AssertionError):
            codec(rows[1:], mark)
        with self.assertRaises(AssertionError):
            codec([*rows, rows[0]], mark)

    def test_utility(self):
        r = {
            "T": "7.5",
            "start": "3",
            "final_t": "7.1",
            "final_side": "-1",
            "final_at": "11",
        }
        test = [
            r,
            dict(r, final_t="7.0"),
            dict(r, final_at="9"),
            dict(r, final_side="0"),
            dict(r, T="8", final_at="11", final_side="1", final_t=""),
            dict(r, final_side="", final_at="", final_t=""),
        ]
        out = answers(test, "final", mark)
        self.assertEqual(
            (out["correcta"], out["erronea"], out["abstencion"]), (2, 3, 1)
        )
        self.assertEqual(
            (out["fp"], out["early"], out["ambig"], out["joint"]), (1, 1, 1, 1)
        )


if __name__ == "__main__":
    unittest.main()
