"""Controles de pérdida de información y de posibles filtraciones entre pares."""

import unittest

import numpy as np

from parejas251 import compare


class PairTest(unittest.TestCase):
    def setUp(self):
        self.a = {"key": "a", "sha": "1", "idx": 0, "onset": 1}
        self.b = {"key": "b", "sha": "2", "idx": 1, "onset": 1}
        self.batch = {"keys": ["a", "b"], "atlas": np.ones((2, 2)), "other": [0, 0]}

    def check(self):
        return compare(self.a, self.b, self.batch, lambda r: np.ones(2))

    def test_claves_no_distinguen_contenido(self):
        self.assertEqual(self.check(), (False, True, True, True))

    def test_diferencia_fuera_del_atlas(self):
        self.batch["other"][1] = 2
        self.assertEqual(self.check(), (False, True, True, False))

    def test_mp4_identico_exige_entradas_identicas(self):
        self.b["sha"] = "1"
        self.batch["other"][1] = 2
        with self.assertRaises(AssertionError):
            self.check()

    def test_faltante_se_excluye_de_igualdad_de_perfil(self):
        self.a["idx"] = None
        self.assertEqual(self.check(), (False, None, None, None))

    def test_desfase_del_reloj(self):
        self.b["onset"] += 0.1
        self.assertEqual(self.check(), (False, False, True, True))


if __name__ == "__main__":
    unittest.main()
