import json
import unittest

import numpy as np
from anillo568 import A, B, analyze, unpack
from contraste568 import contrast
from lotes564 import HERE
from transferir568 import transfer
from radios568 import M, quadratic


def fixture(suffix=""):
    return json.loads((HERE / f"muestras/fixture568{suffix}.json").read_text())


class Testigos(unittest.TestCase):
    def test_entrada_real_del_capturador_swift(self):
        raw = fixture("-limpia")
        self.assertNotIn("conTestigos", analyze(raw))
        z = analyze(raw, 4_000_000)
        self.assertEqual(z["testigosConReferencia"], 8)
        self.assertIsNone(z["t90"])
        self.assertIsNone(z["sinCorregir"]["cruceOptico"])
        self.assertLess(abs(z["conTestigos"]["cruceOptico"] - 6.8), 0.1)

    def test_perdida(self):
        z = analyze(fixture(), 4_000_000)
        self.assertIsNone(z["conTestigos"]["cruceOptico"])
        q = fixture("-limpia")
        for i in range(3):
            q["frames"][200]["ring"][i] = {"status": "lost"}
        self.assertIsNone(analyze(q, 4_000_000)["conTestigos"]["cruceOptico"])

    def test_sin_mirar_el_futuro(self):
        q = fixture("-limpia")
        z = analyze(q, 4_000_000)
        for f in q["frames"]:
            if f["cameraUS"] > 12_000_000:
                for a in f["ring"] + f["zones"]:
                    a["camera"][0] = 8
        self.assertEqual(z, analyze(q, 4_000_000))

    def test_corrupta(self):
        for edit in [
            lambda q: q["ringReferences"].pop(),
            lambda q: q["frames"][180]["ring"].pop(),
            lambda q: q["frames"][1]["ring"][1].update(camera=[0, None, 0]),
        ]:
            q = fixture("-limpia")
            edit(q)
            with self.assertRaises(ValueError):
                unpack(q)

    def test_geometria(self):
        self.assertTrue(np.allclose(A @ np.linalg.pinv(B) @ B, A))
        # El redondeo de diagonales deja al primer diseño casi singular para un ajuste de grado dos.
        self.assertGreater(np.linalg.cond(quadratic(B)), 100)
        self.assertLess(np.linalg.cond(M), 12)

    def test_sin_etiquetas(self):
        twins = [
            q for i, q in transfer() if i["file"] in ("t2-68.json", "t2-reflejo.json")
        ]
        self.assertEqual(len(twins), 2)
        self.assertEqual(twins[0], twins[1])
        a, b = [contrast(q, 4_000_000) for q in twins]
        self.assertEqual(a, b)

    def test_identidad_espacial(self):
        from bancoAnillo568 import panel

        observations = list(panel(7))
        for i in range(4):
            a = observations[8 * i + 1][-1]
            b = observations[8 * i + 7][-1]
            self.assertTrue(np.array_equal(a[:, :13], b[:, :13]))
            self.assertEqual(np.array_equal(a, b), i == 3)


if __name__ == "__main__":
    unittest.main()
