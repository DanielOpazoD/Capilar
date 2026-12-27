"""Pruebas sin datos de examen ni red entrenada."""

import unittest
import numpy as np
from politica82 import decide
from selector82 import families
from evaluar82 import advance
from auditoria.pares import score


class TestDecision(unittest.TestCase):
    def setUp(self):
        self.rule = dict(clock=1, weight=0.65, route=0, cut=6.0)
        self.v = np.array(
            [
                7,
                7,
                7,
                7,
                7,
                7,
                7,
                4,
                0.1,
                0.9,
                0.1,
                1,
                6,
                5,
                3,
                0.2,
                0.1,
                0.7,
                0.3,
                0.9,
                0.05,
            ]
        )

    def test_veto(self):
        self.assertIsNone(decide(None, 3, None, self.rule)[0])
        new, _ = decide(None, 3, self.v, self.rule)
        self.assertEqual(new["at"], 12.9)
        self.v[8] = 1.0
        self.assertIsNone(decide(None, 3, self.v, self.rule)[0])
        self.assertEqual(decide(new, 3, self.v, self.rule)[0], new)

    def test_false(self):
        a = decide(None, 3, self.v, self.rule)[0]
        self.assertTrue(score(dict(key="prueba", start=3, T=None), a)["fp"])
        self.assertTrue(score(dict(key="prueba", start=6, T=7.0), a)["early"])
        self.assertFalse(score(dict(key="prueba", start=3, T=6.5), a)["hit"])
        self.assertTrue(score(dict(key="prueba", start=3, T=6.501), a)["hit"])

    def test_video_individual(self):
        x = np.random.default_rng(82).uniform(0, 1, (9, 12, 77))
        x[:, :, :38] /= x[:, :, :38].sum(-1, keepdims=True)
        for a, b in zip(families(x), families(x[3:4])):
            np.testing.assert_allclose(a[3:4], b)

    def test_stability_required(self):
        m = {
            "81": dict(valid=1, hit=1, precision=1.0, mae=0.3),
            "82": dict(valid=2, hit=2, precision=1.0, mae=0.2),
        }
        p = {"81": dict(bothHit=1), "82": dict(bothHit=1)}
        output = advance(
            dict(
                newFPs=[],
                **{"global": dict(all=m, slow=m, paired=dict(slow=p, total=p))},
            )
        )
        self.assertFalse(output["slowPaired"])
        self.assertTrue(output["globalImproved"])


if __name__ == "__main__":
    unittest.main()
