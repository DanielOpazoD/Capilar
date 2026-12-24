import json
import unittest

import numpy as np

from compresion440 import FILE, HERE, false_alarms, measures, paired, read, signs
from intercambio439 import compare
from riesgo440 import INPUTS, PARAMS, apply, features, fit, predict


class Intervenciones(unittest.TestCase):
    def setUp(self):
        self.mask = np.tile(np.arange(5, dtype=np.uint8)[None, None, :], (15, 2, 1))
        self.b = np.full((*self.mask.shape, 3), 100, dtype=np.uint8)

    def test_identity(self):
        out = compare(self.b, self.b, self.mask)
        self.assertEqual(out["frames"], 0)
        self.assertEqual(out["local"], 0)
        self.assertEqual(out["external"], 0)
        self.assertEqual(out["total"], 0)

    def test_local(self):
        a = self.b.copy()
        a[self.mask < 2, 0] = 110
        out = compare(a, self.b, self.mask)
        self.assertAlmostEqual(out["local"], 100 * np.log(111 / 101))
        self.assertAlmostEqual(out["external"], 0)
        self.assertEqual(out["framesFoot"], 15)

    def test_reference(self):
        a = self.b.copy()
        a[self.mask == 2, 0] = 110
        out = compare(a, self.b, self.mask)
        self.assertAlmostEqual(out["external"], -100 * np.log(111 / 101))
        self.assertEqual(out["framesFoot"], 0)
        self.assertEqual(out["frames"], 15)

    def test_outside(self):
        a = self.b.copy()
        a[self.mask > 2, 0] = 255
        out = compare(a, self.b, self.mask)
        self.assertEqual(out["total"], 0)
        self.assertEqual(out["framesFoot"], 0)
        self.assertEqual(out["frames"], 15)
        self.assertGreater(out["vecino_L1"], 0)

    def test_reverse(self):
        a = self.b.copy()
        a[self.mask < 2, 0] = 107
        a[self.mask == 2, 0] = 112
        direct = compare(a, self.b, self.mask)
        reverse = compare(self.b, a, self.mask)
        self.assertGreater(direct["local"], 0)
        self.assertLess(direct["total"], 0)
        for name in ("local", "external", "total"):
            self.assertAlmostEqual(direct[name], -reverse[name])

    def test_signs(self):
        self.assertEqual(
            signs(np.array([0, 1, -1, 1e-12])), {"positive": 1, "negative": 1, "tie": 2}
        )


class Riesgo(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(439)
        self.z = {name: rng.uniform(0, 1, size=4) for name in INPUTS}
        self.z.update(
            valid=np.array([1, 1, 0, 1]),
            g=rng.normal(size=(4, 38, 13)),
            b=rng.normal(size=(4, 38, 13)),
        )

    def test_single(self):
        x = features(self.z)
        z = {k: v[:1] for k, v in self.z.items()}
        np.testing.assert_allclose(features(z), x[:1], rtol=0, atol=1e-12)
        if PARAMS.exists():
            self.assertAlmostEqual(predict(z)[0], predict(self.z)[0])
            self.assertIsNone(predict(self.z)[2])

    def test_invalid(self):
        self.z["g"][0, 1, 0] = np.nan
        with self.assertRaises(ValueError):
            features(self.z)

    def test_scaling(self):
        x = features(self.z)
        y = np.array([0, 1, 1, 0])
        np.testing.assert_allclose(
            apply(x, fit(x, y)), apply(2 * x, fit(2 * x, y)), atol=1e-6
        )


@unittest.skipUnless(FILE.exists(), "Faltan diagnósticos generados desde los MP4")
class Verificacion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read()
        cls.summary = json.loads((HERE / "Compresion440.json").read_text())

    def test_content(self):
        self.assertEqual(len({k[1] for k in self.data}), 96)
        self.assertEqual(len(self.data), 384)
        for scene in self.data.values():
            for r in scene.values():
                self.assertLessEqual(int(r["framesFoot"]), int(r["frames"]))
                self.assertLessEqual(int(r["frames"]), 15)
                self.assertGreater(int(r["centro_n"]), 0)

    def test_fp(self):
        rows = false_alarms(self.data)
        self.assertEqual(rows, self.summary["falseAlarms"])
        self.assertEqual(sum(r["bank"] == "436" for r in rows), 2)
        self.assertEqual(sum(r["bank"] == "436R" for r in rows), 3)

    def test_reproduce(self):
        self.assertEqual(paired(self.data), self.summary["paired"])
        for t in (0, 1):
            q = measures(self.data, t)
            self.assertEqual(q, self.summary["windows"]["all"][t])
            for block in q.values():
                self.assertAlmostEqual(
                    sum(v["shareL1"] for v in block["regions"].values()), 1
                )
                self.assertEqual(
                    block["identicalFoot"], block["onlyOutside"] + block["identical"]
                )
                self.assertEqual(sum(block["foot"].values()), block["n"])
