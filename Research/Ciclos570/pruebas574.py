import csv
import json
import unittest

import numpy as np

from banco571 import pack
from criterio574 import criteria
from directa573 import integrate, observe
from inferir573 import infer
from observacion570 import HERE, WORK
from replica574 import commitment


class Fisica(unittest.TestCase):
    def test_velocidad(self):
        t = np.arange(31) * 33333
        s = [{"spin": {"xyz": [np.pi / 180, 0, 0], "offsetUS": 0}} for _ in t]
        pose = integrate(t, s)
        np.testing.assert_allclose(pose[:, 0], t / 1e6, atol=1e-9)
        self.assertTrue(np.isnan(integrate(t, [{}] + s[1:])).all())
        s[0]["spin"]["offsetUS"] = 20001
        self.assertTrue(np.isnan(integrate(t, s)).all())

    def test_mismo_instante(self):
        t = np.array([0, 30000, 60000])
        s = [{"spin": {"xyz": [1, 0, 0], "offsetUS": q}} for q in [15000, -15000, 0]]
        self.assertTrue(np.isnan(integrate(t, s)).all())

    def test_permutacion(self):
        x, _ = pack(5714036)
        p = infer(x)
        np.testing.assert_allclose(infer(x[::-1].copy())[::-1], p, atol=1e-5)
        np.testing.assert_allclose(infer(x[:1])[0], p[0], atol=2e-5)
        self.assertEqual(criteria(x, p)["emit"].dtype, np.bool_)

    def test_ausencia(self):
        x, _ = pack(5714008)
        p = infer(x)
        x[:, :, 48] = 0
        self.assertFalse(criteria(x, p)["emit"].any())

    def test_pesos(self):
        from inferir573 import load

        for i in range(16):
            self.assertFalse(load(i).training)
        self.assertEqual(
            json.loads(json.dumps(commitment())),
            json.loads((HERE / "Sello574.json").read_text()),
        )

    def test_conservacion(self):
        totals = json.loads((HERE / "Resultados574.json").read_text())
        with (HERE / "Decisiones574.csv").open() as f:
            records = list(csv.DictReader(f))
        self.assertEqual(len(records), 14104)
        for bank, meta in totals.items():
            part = [r for r in records if r["banco"] == bank]
            a = meta["metodos"][meta["principal"]]
            self.assertEqual(
                len(part), a["llegadas"] + a["controles"] + a["pendientes"]
            )
            for key, k in [
                ("acierto", "aciertos"),
                ("falso", "falsos"),
                ("anticipacion", "anticipaciones"),
            ]:
                self.assertEqual(sum(z[key] == "1" for z in part), a[k])
            self.assertEqual(
                sum(z["motivo"] == "aceptada" for z in part),
                a["cifras"] + a["falsos"] + a["anticipaciones"],
            )
            self.assertEqual(a["cifras"], a["aciertos"] + a["fuera"])
        self.assertEqual(totals["nativa"]["metodos"]["574"]["falsos_nuevos"], 2)
        self.assertEqual(totals["luz"]["metodos"]["574"]["falsos_nuevos"], 3)


@unittest.skipUnless(
    (WORK / "swift574/p0-0-0.json").exists(), "Requiere las escenas de nativo574.sh"
)
class Archivo(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((WORK / "swift574/p0-0-0.json").read_text())

    def test_inicio(self):
        external, _ = observe(self.d, 4000000)
        found, r = observe(self.d)
        self.assertEqual(r["origen"], "reaparición")
        self.assertEqual(r["inicioUS"], 4000000)
        np.testing.assert_array_equal(found, external)

    def test_corto(self):
        self.d["frames"] = self.d["frames"][:-8]
        self.d["auxiliary570"]["samples"] = self.d["auxiliary570"]["samples"][:-8]
        with self.assertRaises(ValueError):
            observe(self.d, 4000000)

    def test_giro_incompleto(self):
        self.d["auxiliary570"]["samples"][75].pop("spin")
        x, info = observe(self.d, 4000000)
        self.assertFalse(info["giro"])
        self.assertFalse(criteria(x[None], infer(x[None]))["emit"][0])

    def test_luz(self):
        self.d["auxiliary570"]["samples"][90]["torch"] = 0.08
        with self.assertRaises(ValueError):
            observe(self.d, 4000000)

    def test_salto(self):
        self.d["frames"][77]["gap"] = True
        self.d["gaps"] = 1
        with self.assertRaises(ValueError):
            observe(self.d, 4000000)

    def test_falta_textura(self):
        self.d["auxiliary570"]["samples"][120]["texture"][0] = None
        with self.assertRaises(ValueError):
            observe(self.d, 4000000)

    def test_ganancia(self):
        light = json.loads((WORK / "swift574/p0-1-0.json").read_text())
        _, meta = observe(light, 4000000)
        self.assertAlmostEqual(meta["cocienteVerde"], 0.72, delta=0.025)

    def test_tiempos(self):
        self.d["frames"][6]["cameraUS"] = 0
        with self.assertRaises(ValueError):
            observe(self.d, 4000000)


if __name__ == "__main__":
    unittest.main()
