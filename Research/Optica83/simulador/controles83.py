"""Pruebas de separación, integridad de archivos y congruencia de etiquetas."""

import unittest
from collections import Counter
from hashlib import sha256

import numpy as np
from integridad82 import record

import desafio83
import integridad83
from peliculas83 import ROOT, SETS


class Checks(unittest.TestCase):
    def test_separation(self):
        old = []
        new = []
        for group in ("ajuste", "prueba", "testigo", "desafio"):
            old.extend(record(ROOT.parent / "r82" / f"{group}.json"))
        for group in (*SETS, "desafio"):
            new.extend(record(ROOT / f"{group}.json"))
        self.assertEqual(len(new), 1104)
        self.assertEqual(len({r["seed"] for r in new}), 120)
        for field in ("seed", "key", "sha"):
            self.assertTrue({r[field] for r in new}.isdisjoint(r[field] for r in old))
        for field in ("key", "sha"):
            self.assertEqual(len({r[field] for r in new}), 1104)

    def test_challenge(self):
        rows = record(ROOT / "desafio.json")
        cells = Counter()
        for i, seed in enumerate(desafio83.SEEDS):
            block = rows[6 * i : 6 * i + 6]
            r = block[2]
            t = r["T"]
            length = r["artifactDuration82"]
            self.assertTrue(0.26 <= length < 0.49 or 1.96 <= length < 2.85)
            self.assertTrue(0 < r["artifactStart82"] < 10 - length)
            self.assertEqual([a["T"] for a in block], [t, None] * 3)
            self.assertEqual({a["seed"] for a in block}, {seed})
            for field in (
                "artifactStart82",
                "artifactDuration82",
                "artifactStrength82",
            ):
                self.assertEqual(len({a[field] for a in block[2:]}), 1)
            cells[
                r["camera81"],
                r["tissue81"] > 1,
                4 if t < 6 else 6 if t < 8 else 8,
                length > 1,
            ] += 1
        self.assertEqual(len(cells), 24)
        self.assertEqual(set(cells.values()), {1})

    def test_seals(self):
        for group, report in record(integridad83.REPORT)["groups"].items():
            self.assertEqual(
                report["manifest"],
                sha256((ROOT / f"{group}.json").read_bytes()).hexdigest(),
            )
            for i in (1, 3, 6, 7, 8, 9):
                self.assertEqual(report[str(i)]["early"], 0)
        report = record(desafio83.REPORT)
        self.assertEqual(
            report["manifest"], sha256((ROOT / "desafio.json").read_bytes()).hexdigest()
        )
        self.assertEqual(report["light"]["early"] + report["perfusion"]["early"], 0)

    def test_targets(self):
        expected = []
        for group in ("ajuste", "prueba"):
            expected.extend(
                r["key"] for r in record(ROOT.parent / "r82" / f"{group}.json")
            )
        with np.load(ROOT / "latente.npz", allow_pickle=False) as f:
            self.assertEqual(f["keys"].tolist(), expected)
            d = f["d"]
            self.assertEqual(d.shape, (1500, 38))
            self.assertEqual(d.dtype, np.float32)
            self.assertTrue(np.isfinite(d).all())
            self.assertFalse(d[4::10].any())
            self.assertLess(d.min(), 0)
            for j in (8, 9):
                mask = d[3::10].any(1) & d[j::10].any(1)
                self.assertEqual(mask.sum(), 149)
                np.testing.assert_array_equal(d[j::10][mask], d[3::10][mask])


if __name__ == "__main__":
    unittest.main()
