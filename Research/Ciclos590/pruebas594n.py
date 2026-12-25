"""Controles del puente pasivo de 21 zonas. No cargan modelos ni predicciones."""

import json
import os
import unittest
from collections import Counter
from pathlib import Path

import numpy as np
from nativo580 import observe580
from observacion576 import features

from nativo594 import ROOT, read, samples


class Native(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(os.environ.get("CAPILAR_CUADROS594", ROOT))
        if not root.exists() and "CAPILAR_CUADROS594" not in os.environ:
            raise unittest.SkipTest("Generar primero el banco con cuadros594.sh")
        cls.rows = list(samples(root))
        cls.plan = json.loads((root / "plan594.json").read_bytes())
        cls.bank = root / "camara594"
        cls.valid = next(r for r in cls.plan if r["fallo"] is None)
        cls.doc = (cls.bank / cls.valid["id"]).read_bytes()
        cls.release = 4_000_000

    def test_design(self):
        self.assertEqual(len(self.rows), 360)
        self.assertEqual(len({r[0] for r in self.rows}), 360)
        self.assertEqual(len({r[1] for r in self.rows}), 32)
        n = Counter(r[2] for r in self.rows)
        self.assertEqual((n["llega"], n["copia"], n["pendiente"]), (96, 8, 32))
        self.assertEqual(sum(r[3] is not None for r in self.rows), 96)
        self.assertEqual(sum((r[3] or 0) >= 6 for r in self.rows), 48)
        self.assertEqual(sum((r[3] or 0) >= 7.5 for r in self.rows), 24)
        self.assertEqual(
            sorted(Counter((r["quieta"], r["luz"]) for r in self.plan).values()),
            [90] * 4,
        )
        for r, m in zip(self.rows, self.plan, strict=True):
            self.assertEqual(r[0], m["id"])
            if m["fallo"] is None:
                for v in r[4:]:
                    self.assertTrue(np.isfinite(v).all())
            else:
                self.assertTrue(np.isnan(r[4][101:]).all())

    def test_twins(self):
        for i, r in enumerate(self.rows):
            if r[2] == "copia":
                j = next(
                    k
                    for k, m in enumerate(self.plan)
                    if m["grupo"] == r[1] and m["variante"] == "llega"
                )
                self.assertNotEqual(r[0], self.rows[j][0])
                self.assertIsNone(r[3])
                self.assertIsNotNone(self.rows[j][3])
                self.assertEqual(
                    (self.bank / r[0]).read_bytes(),
                    (self.bank / self.rows[j][0]).read_bytes(),
                )
                for x, y in zip(self.rows[i][4:], self.rows[j][4:], strict=True):
                    np.testing.assert_array_equal(x, y)

    def test_alignment(self):
        doc = json.loads(self.doc)
        z, q, p, err = read(doc, self.release)
        self.assertIsNone(err)
        self.assertEqual(z.shape, (121, 21, 3))
        self.assertEqual(q.shape, (121, 21))
        self.assertEqual(p.shape, (121, 2))
        for k, j in [(0, 0), (19, 57), (20, 120), (100, 360), (120, 420)]:
            frame = doc["frames"][j]
            actual = [t["camera"] for t in frame["zones"] + frame["ring"]]
            np.testing.assert_array_equal(z[k], actual)
            np.testing.assert_array_equal(
                q[k], doc["auxiliary570"]["samples"][j]["texture"]
            )
        x, y, _ = observe580(doc, self.release)
        np.testing.assert_array_equal(features(z, q, p)[:81], x)
        np.testing.assert_array_equal(features(z, q, p), y)

    def test_tail_never_replaces_prefix(self):
        doc = json.loads(self.doc)
        before = read(doc, self.release)
        # Un hueco en la cola elimina solo esa confirmación.
        doc["frames"][390]["gap"] = True
        doc["gaps"] += 1
        after = read(doc, self.release)
        self.assertIsNotNone(after[-1])
        for x, y in zip(before[:3], after[:3], strict=True):
            np.testing.assert_array_equal(x[:101], y[:101])
            self.assertTrue(np.isnan(y[101:]).all())

    def test_gyro_deadline(self):
        doc = json.loads(self.doc)
        spin = doc["auxiliary570"]["samples"][360]["spin"]
        spin["offsetUS"] = 4000
        before = read(doc, self.release)
        spin["xyz"][0] += 0.06
        after = read(doc, self.release)
        self.assertIsNone(after[-1])
        np.testing.assert_array_equal(before[2][:101], after[2][:101])
        self.assertFalse(np.array_equal(before[2][101:], after[2][101:]))

    def test_bad_reference(self):
        for release in (None, 4_000_001, False):
            z, q, p, err = read(json.loads(self.doc), release)
            self.assertIsNotNone(err)
            for trace in [z, q, p]:
                self.assertTrue(np.isnan(trace).all())

    def test_gap_and_torch(self):
        for field in ("gap", "torch", "ring"):
            doc = json.loads(self.doc)
            if field == "gap":
                doc["frames"][210]["gap"] = True
                doc["gaps"] += 1
            elif field == "torch":
                doc["auxiliary570"]["samples"][210]["torch"] += 0.08
            else:
                doc["frames"][210]["ring"].pop()
            z, q, p, err = read(doc, self.release)
            self.assertIsNotNone(err)
            for trace in [z, q, p]:
                self.assertTrue(np.isnan(trace).all())


if __name__ == "__main__":
    unittest.main()
