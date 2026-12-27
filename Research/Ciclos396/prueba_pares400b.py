"""Verifica pares400 con respuestas ficticias, sin abrir la evaluación."""

import json
import unittest

from banco400 import GROUPS, ROOT
from metricas400 import mark
from pares400 import HERE, READERS, answers, audit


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
        physical = json.loads((HERE / "Pixeles400b.json").read_text())
        proof = json.loads((HERE / "Banco400b.json").read_text())["proof"]
        r = audit(rows, physical, proof, mark)
        self.assertTrue(r["coincidenTodos"])
        self.assertEqual(r["total"]["respuestas"]["final"]["abstencion"], 384)
        self.assertEqual(r["total"]["limites"]["pelicula"]["techoConCruce"], 377)
        self.assertEqual(r["total"]["limites"]["T90+0.5"]["techoConCruce"], 365)
        self.assertEqual(r["target"]["limites"]["8.00"]["techoConCruce"], 182)
        self.assertLessEqual(r["late"]["limites"]["8.00"]["techoConCruce"], 8)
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

    def test_utility(self):
        r = {
            "T": "6.5",
            "start": "3",
            "final_t": "6.1",
            "final_side": "-1",
            "final_at": "10",
        }
        test = [
            r,
            dict(r, final_t="6.0"),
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
