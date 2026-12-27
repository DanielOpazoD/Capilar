"""La contribución de cada cámara y los pasos de una a varias lecturas."""

import unittest

import numpy as np

import pruebas648
from decision651 import combine
from ensayo649 import NAME, swift_metrics
from familias652 import summarize


class AdditionalChecks(unittest.TestCase):
    def test_two_paths(self):
        for j in (649, 651):
            path = swift_metrics(j)
            self.assertNotEqual(path.name.casefold(), (NAME + ".json").casefold())
        self.assertNotEqual(swift_metrics(649), swift_metrics(651))

    def test_union(self):
        a = pruebas648.Choices()
        a.setUp()
        f = {"camPower": np.zeros(4), "envNear": np.zeros(4)}

        def run():
            return combine(f, a.h, a.k, a.d, a.prev, a.base, a.alt, a.j, a.ok)

        d = run()
        self.assertAlmostEqual(d["651J"][0], 4.1)
        self.assertAlmostEqual(d["651T"][1], 4.024)
        f["camPower"][1] = 0.03
        self.assertAlmostEqual(run()["651T"][1], 4.174)
        a.j["score"][0] = 3.7
        d = run()
        self.assertTrue(np.isnan(d["648D"][0]))
        self.assertTrue(np.isfinite(d["648S"][0]))
        self.assertEqual(d["651J"][0], d["648S"][0])
        self.assertTrue(all(np.isnan(t[2:]).all() for t in d.values()))

    def test_families(self):
        na = np.nan
        table = dict(
            group=np.array([1, 2, 1, 2]),
            case=np.array(["llega", "llega", "mixta", "pendiente"]),
            source=np.array(["general"] * 4),
            t=np.array([2.0, 6.0, na, na]),
            b=np.array([[na] * 3, [6.5, na, na], [na, 3, na], [na] * 3]),
            y=np.array([[na, 2.2, 2.0], [6.0, 6.1, na], [3, na, na], [7, na, na]]),
        )
        s = summarize(table, "general")
        self.assertEqual(s["familias_primera_cifra"], 1)
        self.assertEqual(s["altas"], 3)
        self.assertEqual(s["aciertos_antes"], 0)
        self.assertEqual(s["cambios_a_acierto"], 1)
        self.assertEqual(s["fp_antes"], s["fp_despues"])
        self.assertEqual(s["fp_nuevos"], 1)
        self.assertEqual(s["anticipaciones_nuevas"], 1)


if __name__ == "__main__":
    unittest.main()
