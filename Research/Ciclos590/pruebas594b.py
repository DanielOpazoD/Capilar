"""Valida el soporte fijo de 594B sin cargar predicciones."""

import json
import os
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

from nativo594 import ROOT
from nativo594 import samples as strict_samples
from nativo594b import read, samples, support


class Support(unittest.TestCase):
    @staticmethod
    def fixture(missing):
        refs = [{"state": "missing" if i in missing else "ready"} for i in range(21)]
        return {"references": refs[:13], "ringReferences": refs[13:]}

    def test_support(self):
        for lost in ([], [4], [4, 9], [4, 9, 12]):
            np.testing.assert_array_equal(
                np.flatnonzero(~support(self.fixture(lost))), lost
            )

    def test_low_support(self):
        # Centro, una referencia periférica, demasiadas pérdidas o zona unilateral.
        for lost in (
            [6],
            [13],
            [20],
            [0, 2, 4, 8],
            [3, 7, 8],
            [1, 4, 5],
            [0, 1, 2],
            [9, 10, 11],
        ):
            with self.assertRaises(ValueError):
                support(self.fixture(lost))

    def test_malformed(self):
        for doc, release in (({}, 4_000_000), (None, None), (self.fixture([4]), 0)):
            z, q, p, error = read(doc, release)
            self.assertIsNotNone(error)
            for a in [z, q, p]:
                self.assertTrue(np.isnan(a).all())


class Native(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(os.environ.get("CAPILAR_CUADROS594", ROOT))
        if not root.exists() and "CAPILAR_CUADROS594" not in os.environ:
            raise unittest.SkipTest("Generar primero el banco con cuadros594.sh")
        cls.strict = list(strict_samples(root))
        cls.partial = list(samples(root))
        cls.row = next(r for r in cls.partial if np.isnan(r[4][0, :, 0]).sum() == 3)
        cls.doc = (root / "camara594" / cls.row[0]).read_bytes()
        cls.release = 4_000_000

    def test_identity_and_accounting(self):
        areas = Counter()
        for strict, partial in zip(self.strict, self.partial, strict=True):
            self.assertEqual(strict[:4], partial[:4])
            z, q, p = partial[4:]
            keep = np.isfinite(z[0, :, 0])
            self.assertTrue(np.isfinite(p).all())
            self.assertTrue(keep[13:].all())
            for a in (z, q):
                self.assertTrue(np.isfinite(a[:, keep]).all())
                self.assertTrue(np.isnan(a[:, ~keep]).all())
            areas[int(keep[:13].sum())] += 1
            if keep.all():
                for a, b in zip(strict[4:], partial[4:], strict=True):
                    np.testing.assert_array_equal(a, b)
            else:
                self.assertTrue(np.isnan(strict[4]).all())
        self.assertEqual(areas, {13: 338, 12: 11, 10: 11})

    def test_exact_observations(self):
        doc = json.loads(self.doc)
        z, q, _p = self.row[4:]
        keep = support(doc)
        self.assertEqual(int(keep.sum()), 18)
        for i, j in enumerate([*range(0, 60, 3), *range(120, 421, 3)]):
            frame = doc["frames"][j]
            rgb = [
                patch["camera"]
                for k, patch in enumerate(frame["zones"] + frame["ring"])
                if keep[k]
            ]
            np.testing.assert_array_equal(z[i, keep], rgb)
            texture = np.array(doc["auxiliary570"]["samples"][j]["texture"], float)
            np.testing.assert_array_equal(q[i], texture)

    def test_new_loss_no_cherry_picking(self):
        for j in (21, 120, 211):
            doc = json.loads(self.doc)
            # Se pierde un parche válido, incluso entre dos muestras de la rejilla.
            doc["frames"][j]["zones"][3] = {"status": "lost"}
            z, q, p, err = read(doc, self.release)
            self.assertIsNotNone(err)
            for a in (z, q, p):
                self.assertTrue(np.isnan(a).all())

    def test_no_signal_without_reference(self):
        doc = json.loads(self.doc)
        doc["auxiliary570"]["samples"][150]["texture"][4] = 0.25
        z, _, _, err = read(doc, self.release)
        self.assertIsNotNone(err)
        self.assertTrue(np.isnan(z).all())

    def test_truncated_tail(self):
        doc = json.loads(self.doc)
        doc["frames"][390]["ring"][2] = {"status": "lost"}
        z, q, p, err = read(doc, self.release)
        self.assertIsNotNone(err)
        for a, b in zip(self.row[4:], (z, q, p), strict=True):
            np.testing.assert_array_equal(a[:101], b[:101])
            self.assertTrue(np.isnan(b[101:]).all())

    def test_locked_camera(self):
        for key in ("torch", "settings", "gap"):
            doc = json.loads(self.doc)
            sample = doc["auxiliary570"]["samples"][157]
            if key == "torch":
                sample["torch"] = 0.1
            elif key == "settings":
                sample["settings"][0] = 0.25
            else:
                doc["frames"][157]["gap"] = True
                doc["gaps"] += 1
            z, q, p, err = read(doc, self.release)
            self.assertIsNotNone(err)
            for a in [z, q, p]:
                self.assertTrue(np.isnan(a).all())


if __name__ == "__main__":
    unittest.main()
