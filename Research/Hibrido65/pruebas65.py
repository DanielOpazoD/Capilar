"""Pruebas reproducibles del generador y de los resultados registrados, sin nube."""

import json
import unittest

import numpy as np
import torch

from banco65 import make_cases
from crear65 import local_library
from datos65 import HERE, signature
from generar65 import descriptor
from motor65 import contact, locked
from piel65 import ARMS, plate


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.lib = local_library(64)
        cls.seed = 2211040
        cls.hands = [plate("giro", cls.seed, k, False, cls.lib) for k in ARMS]

    def test_cloud(self):
        meta = json.loads((HERE / "Nube.json").read_text())
        self.assertEqual(meta["maps"], 360)
        self.assertTrue(meta["restored"])
        self.assertEqual(len(meta["replicas"]), 3)
        for r in meta["replicas"]:
            self.assertEqual(r["program"], signature(HERE / "generar65.py"))
            self.assertEqual(r["physics"], signature(HERE / "fisica_gpu.py"))
            self.assertEqual(r["index"], meta["replicas"].index(r))
            self.assertGreater(r["minJacobian"], 0.40)

    def test_material(self):
        a = self.lib[1]
        b = local_library(64)[1]
        c = local_library(67)[1]
        for k in a:
            np.testing.assert_array_equal(a[k], b[k])
        self.assertFalse(np.array_equal(a["albedo"], c["albedo"]))
        self.assertTrue(np.all(a["tau"][:, 0] < a["tau"][:, 1]))
        self.assertTrue(np.all(a["det"] > 0.40))

    def test_statistics(self):
        x = torch.full((4, 60, 24), 0.6)
        self.assertEqual(descriptor(x).shape, (4, 15))
        self.assertTrue(torch.isfinite(descriptor(x)).all())

    def test_isolation(self):
        config, base = self.hands[0]
        for c, h in self.hands:
            self.assertEqual(c, config)
            self.assertEqual(h.target, base.target)
        _, shape, skin, moving = [h for _, h in self.hands]
        np.testing.assert_array_equal(shape.depth, moving.depth)
        np.testing.assert_array_equal(shape.owner, moving.owner)
        np.testing.assert_array_equal(skin.rest, moving.rest)
        self.assertFalse(np.array_equal(shape.rest, skin.rest))

    def test_clock(self):
        cfg, h = self.hands[0]
        t = np.arange(0.0, 10.001, 0.01)
        for i, (kind, target, v) in enumerate(make_cases(self.seed)):
            r = dict(cfg, law61=kind, goal=target, virtual=v, limit61=0.105)
            if i == 4:
                r["delay54"] *= 2
            d = locked(h, h, r, t)[3]
            for _, hand in self.hands[1:]:
                np.testing.assert_array_equal(locked(hand, h, r, t)[3], d)
            if target:
                self.assertLess(abs(np.interp(target, t, d) - 0.10), 0.001)
            if kind == "detenido":
                self.assertGreater(d.min(), 0.10)
            if kind == "nulo":
                self.assertEqual(d.max(), 0.0)
            if i == 0:
                fast = d
            if i == 4:
                np.testing.assert_allclose(fast[:501], d[::2], atol=1.0e-6)

    def test_inverse_replay(self):
        x = json.loads((HERE / "Inversion.json").read_text())
        self.assertEqual(x["hands"], 80)
        self.assertEqual(x["correctedHands"], 5)
        self.assertLessEqual(x["corrected"], 0.12)
        self.assertEqual(x["over"], 0)
        self.assertEqual(x["replay"]["tested"], 100)
        for d in x["replay"]["differences"]:
            self.assertEqual(d["field"], "seconds")
            self.assertLess(abs(float(d["before"]) - float(d["after"])), 0.5)

    def test_contact(self):
        _, hand = self.hands[-1]
        mask, _, _ = hand.operator(0.0)
        factors = [contact(hand, mask, 0.0, x) for x in (0.0, 0.65, 0.92)]
        np.testing.assert_array_equal(factors[0], 1.0)
        self.assertTrue((factors[1] >= factors[2]).all())
        self.assertLess(factors[2].min(), 0.5)
        self.assertGreater(factors[2].min(), 0.0)
        np.testing.assert_array_equal(factors[2][hand.owner != hand.target], 1.0)
        self.assertGreater(contact(hand, mask, 0.98, 0.92).min(), 0.999)

    def test_shadow_reports(self):
        r = json.loads((HERE / "Sombras.json").read_text())
        self.assertEqual((r["hands"], r["files"]), (28, 420))
        for v in r["metrics"].values():
            self.assertEqual(v["total"]["crossings"], 84)
            self.assertEqual(v["total"]["controls"], 56)
            self.assertEqual(v["total"]["false_control"], v["fpNull"] + v["fpStalled"])
        self.assertLessEqual(r["inverse"], 0.12)
        self.assertEqual(
            json.loads((HERE / "Contacto.json").read_text())["movil"]["pressed"]["n"], 74
        )

    def test_results(self):
        r = json.loads((HERE / "Resultados.json").read_text())
        self.assertEqual(r["control"]["files"], 1600)
        self.assertEqual(r["control"]["curves"], 400)
        self.assertEqual(r["control"]["beforeEqual"], 320)
        self.assertEqual(r["control"]["hands"], 80)
        self.assertEqual(len(set(r["realismo"]["sample"])), 40)
        f = 0
        for k in ARMS:
            a = r["motor"]["summary"][k]
            z = a["total"]
            self.assertEqual(z["crossings"], 240)
            self.assertEqual(z["controls"], 160)
            self.assertLessEqual(z["hit"], z["valid"])
            self.assertEqual(a["glove"]["total"] + a["bare"]["total"], 400)
            self.assertEqual(z["fp"], sum(r["perArm"][k].values()))
            f += z["fp"]
        self.assertEqual(f, len(r["fp"]))
        self.assertEqual(r["realismo"]["render"]["fotos"]["18"]["nRef"], 37)


if __name__ == "__main__":
    unittest.main()
