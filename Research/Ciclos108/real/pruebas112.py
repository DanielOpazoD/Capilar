"""Pruebas sin video de personas ni datos de evaluación."""

from unittest import TestCase, main
import numpy as np

from real112 import MASK, N, PROXIMAL, QUAD, group_stats, summarize


class Comparacion(TestCase):
    def setUp(self):
        self.rgb = np.full((11, 2 * N, N, 3), 100, dtype=np.uint8)

    def summary(self):
        return summarize(self.rgb, np.zeros((11, 2)), 1.0, 48.0)

    def test_separacion(self):
        self.assertTrue(all(not (MASK & p).any() for p in PROXIMAL))
        self.assertEqual(len(np.unique(QUAD[MASK])), 4)
        self.assertEqual(len(set(np.bincount(QUAD[MASK]))), 1)

    def test_cambio_global(self):
        self.rgb[-3:, :, :, 1] = 70
        s = self.summary()
        self.assertEqual(s["deltaVerde"], -30)
        self.assertAlmostEqual(s["deltaColor"], 100 * np.log(101 / 71))
        self.assertAlmostEqual(s["diferencial"], 0)
        self.assertAlmostEqual(s["variacionReferencia"], 0)

    def test_cambio_focal(self):
        self.rgb[-3:, MASK, 1] = 70
        s = self.summary()
        self.assertEqual(s["deltaProximal"], 0)
        self.assertAlmostEqual(s["diferencial"], s["deltaColor"])
        self.assertAlmostEqual(s["dispersionCuadrantes"], 0)
        self.rgb[-3:, MASK & (QUAD == 0), 1] = 110
        self.assertGreater(self.summary()["dispersionCuadrantes"], 0)

    def test_referencia_inestable(self):
        self.rgb[-3:, PROXIMAL[0], 1] = 70
        self.assertGreater(self.summary()["variacionReferencia"], 0)
        self.assertEqual(self.summary()["deltaColor"], 0)

    def test_media_y_mediana_del_techo(self):
        self.rgb[0, MASK, 0] = 250
        s = self.summary()
        self.assertAlmostEqual(s["rojo250Pct"], 100 / 11)
        self.assertEqual(s["medianaRojo250Pct"], 0)
        self.assertEqual(group_stats([s])["medianaRojo250Pct"], [0.] * 5)


if __name__ == "__main__":
    main()
