"""Pruebas del muestreo de tiempos sin consultar películas ni al lector."""

from collections import Counter
import unittest

from generar150 import design, SEEDS


class Diseno(unittest.TestCase):
    def setUp(self):
        self.sample = [design(seed) for seed in SEEDS]

    def test_intervalo(self):
        times = [t for c, a, e, t in self.sample]
        self.assertEqual(len(times), 96)
        self.assertEqual(len(set(times)), 96)
        self.assertTrue(all(6 <= t < 8 for t in times))
        self.assertEqual(Counter(int((t - 6) * 2) for t in times), {j: 24 for j in range(4)})

    def test_estratos(self):
        counts = Counter(
            (c, a > 1, int((t - 6) * 12)) for c, a, e, t in self.sample
        )
        self.assertEqual(counts, {
            (c, increased, j): 1
            for c in ("examen", "replica") for increased in (True, False)
            for j in range(24)
        })

    def test_contraste(self):
        increased = Counter(
            (c, a, int((t - 6) * 2)) for c, a, e, t in self.sample if a != 1
        )
        self.assertEqual(increased, {
            (c, a, j): 2
            for c in ("examen", "replica") for a in (2.0, 3.25, 4.5)
            for j in range(4)
        })
        self.assertTrue(all(
            e in (0.88, 1.16, 1.48, 1.8, 2.1) if a > 1 else e == 1
            for c, a, e, t in self.sample
        ))

    def test_orden(self):
        self.assertEqual(self.sample, [design(s) for s in reversed(SEEDS)][::-1])


if __name__ == "__main__":
    unittest.main()
