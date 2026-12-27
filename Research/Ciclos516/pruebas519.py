"""Comprobar escala, soporte, comparación por mano y promedio antes del MAE."""

import json
import unittest

import numpy as np
import torch

from restaurar519 import evaluate, pair_indices, report, summary
from train517 import Model


def sample():
    rows = [
        {
            "tag": "prueba",
            "seed": 7,
            "case": "llega",
            "crf": c,
            "valid": True,
            "origin": 1.0 if c != 28 else 1.1,
        }
        for c in (18, 0, 28)
    ]
    x = np.zeros((3, 19, 372), dtype="f")
    a = x[:, :, 248:364].reshape(3, 19, 29, 4)
    a[:, :, :, 3] = 1
    a[[0, 2], :, :25, :3] = 0.02
    return rows, x, a


def models(i):
    # Tras spatial el contraste pasa de 0,02 a 1. Sesgos opuestos tras restaurar.
    m = Model(i // 4)
    with torch.no_grad():
        m.restore.weight.zero_()
        m.restore.bias.fill_(-0.5 if m.arm == 2 else -1.5)
    return m


class Prueba519(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.threads = torch.get_num_threads()
        torch.set_num_threads(1)

    @classmethod
    def tearDownClass(cls):
        torch.set_num_threads(cls.threads)

    def test_escala_y_promedio(self):
        rows, x, _a = sample()
        out = report(evaluate(rows, x, models))
        json.dumps(out, allow_nan=False)
        y = out["both"]["all"]
        self.assertEqual(y["hands"], 1)
        self.assertEqual(y["pairs"], 2)
        self.assertEqual(y["handsImproved"], 1)
        self.assertEqual(out["both"]["sameOrigin"]["pairs"], 1)
        self.assertEqual(out["crf28"]["sameOrigin"]["pairs"], 0)
        self.assertEqual(out["crf18"]["tail"]["cellTimes"], 100)
        np.testing.assert_allclose(
            list(y["maeByPair"].values()), [0.02, 0.01, 0.01, 0], atol=1e-7
        )

    def test_mascaras(self):
        rows, x, a = sample()
        a[0, :, 1, :] = [0.7, 0.8, 0.9, 0]
        a[1, :, 0, :] = [0.7, 0.8, 0.9, 0]
        a[1, -1, 25:, :] = 0
        rows[2]["valid"] = False
        out = report(evaluate(rows, x, models))
        self.assertEqual(out["both"]["all"]["cellTimes"], 23 * 18)
        self.assertEqual(out["both"]["all"]["invalid"], 1)
        self.assertEqual(out["both"]["tail"]["cellTimes"], 23 * 3)
        self.assertAlmostEqual(out["both"]["all"]["maeByPair"]["observed"], 0.02)

    def test_agrupacion(self):
        rows, x, _a = sample()
        self.assertEqual(list(pair_indices(rows)), [(1, 0), (1, 2)])
        for mismatch in (rows[:2], rows + rows[:1]):
            with self.assertRaises(ValueError):
                list(pair_indices(mismatch))
        with self.assertRaises(ValueError):
            evaluate(rows, x[:1], models)

    def test_peso_por_mano(self):
        data = [
            {"seed": s, "valid": True, "all": {"n": n, "mae": [1, 0, 0, m]}}
            for s, n, m in ((1, 2, 0), (1, 1, 0), (2, 3, 2))
        ]
        r = summary(data)
        self.assertAlmostEqual(r["ensembleMinusObservedByHand"], 0)
        self.assertAlmostEqual(r["maeByCellTime"]["ensemble"], 1)
        self.assertAlmostEqual(r["maeByPair"]["ensemble"], 2 / 3)
        self.assertEqual(r["bootstrap95ByHand"], [-1, 1])


if __name__ == "__main__":
    unittest.main()
