"""Pruebas de integridad de la entrada independiente de los modelos."""

import json
import unittest
from copy import deepcopy

import numpy as np
from directa573 import observe

from nativo580 import WORK, _clip, _gyro, observe580

BANK = WORK / "nativo"


class Ventana(unittest.TestCase):
    def test_muestra_adelantada(self):
        t = np.array([0, 33333, 66667, 100000])
        samples = [{"spin": {"offsetUS": 0, "xyz": [1.0, 0.0, 0.0]}} for _ in t]
        samples[-1]["spin"] = {"offsetUS": 1, "xyz": [17.0, 2.0, 0.0]}
        pose, n = _gyro(t, samples, 100000)
        self.assertEqual(n, 1)
        self.assertTrue(np.isfinite(pose).all())
        np.testing.assert_array_equal(pose[-1], pose[-2])
        samples[-1]["spin"].pop("xyz")
        np.testing.assert_array_equal(_gyro(t, samples, 100000)[0], pose)

    def test_muestra_en_plazo(self):
        t = np.array([0, 33333, 66667, 100000])
        samples = [{"spin": {"offsetUS": 0, "xyz": [1.0, 0.0, 0.0]}} for _ in t]
        pose, n = _gyro(t, samples, 100000)
        self.assertEqual(n, 0)
        self.assertAlmostEqual(pose[-1, 0], np.rad2deg(0.1), places=7)

    def test_no_extrapola_si_faltan_cuadros(self):
        t = np.array([0, 33333, 100000])
        samples = [{"spin": {"offsetUS": 1, "xyz": [1.0, 0.0, 0.0]}} for _ in t]
        pose, n = _gyro(t, samples, 100000)
        self.assertEqual(n, 1)
        self.assertTrue(np.isnan(pose).all())


@unittest.skipUnless(
    (BANK / "pruebas.json").is_file(), "Generar escenas con nativo580.sh"
)
class Archivo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan = json.loads((BANK / "pruebas.json").read_text())
        cls.profiles = [r["file"] for r in plan if r["kind"] == "llega"]
        assert len(cls.profiles) == 32

    def test_tiempos_en_cuadro(self):
        doc = json.loads((BANK / self.profiles[0]).read_text())
        x, longer, meta = observe580(doc, 4019000)
        self.assertTrue(np.isnan(x).all() and np.isnan(longer).all())
        self.assertIn("cameraUS", meta["fallo"])

    def test_invarianza(self):
        counts = [0, 0]
        for file in self.profiles:
            doc = json.loads((BANK / file).read_text())
            x, longer, meta = observe580(doc, 4000000)
            self.assertTrue(np.isfinite(longer).all())
            np.testing.assert_array_equal(x, longer[:81])
            old, _ = observe(doc, 4000000)
            np.testing.assert_array_equal(old[:80], x[:80])
            np.testing.assert_array_equal(old[:, :46], x[:, :46])
            tests = [(360, 8), (420, 10)]
            for i, sec in tests:
                alter = deepcopy(doc)
                spin = alter["auxiliary570"]["samples"][i]["spin"]
                late = spin["offsetUS"] > 0
                self.assertEqual(int(late), meta[f"girosPosteriores{sec}"])
                if not late:
                    continue
                counts[int(sec == 10)] += 1
                # La cámara sí llegó a tiempo. Cambiar solo movimiento posterior.
                spin["xyz"] = [10.0, -10.0, 1.0]
                xx, ll, _ = observe580(alter, 4000000)
                np.testing.assert_array_equal(xx, x)
                np.testing.assert_array_equal(
                    ll[: 10 * sec + 1], longer[: 10 * sec + 1]
                )
        self.assertTrue(min(counts) > 0)

    def test_cola_perdida(self):
        doc = json.loads((BANK / self.profiles[0]).read_text())
        x, _, _ = observe580(doc, 4000000)
        for fault in ("truncar", "giro", "textura", "hueco", "ajuste", "luz"):
            a = deepcopy(doc)
            post = a["auxiliary570"]["samples"][381]
            if fault == "truncar":
                a = _clip(doc, 12000000)
            if fault == "giro":
                post.pop("spin")
            if fault == "textura":
                post["texture"][0] = None
            if fault == "hueco":
                a["frames"][381]["gap"] = True
                a["gaps"] += 1
            if fault == "ajuste":
                post["settings"][0] = 0.2
            if fault == "luz":
                post["torch"] = 0.6
            xx, ll, meta = observe580(a, 4000000)
            self.assertTrue(np.isnan(ll).all())
            self.assertIn("falloLargo", meta)
            np.testing.assert_array_equal(x, xx)


if __name__ == "__main__":
    unittest.main()
