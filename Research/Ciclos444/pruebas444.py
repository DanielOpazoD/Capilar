"""Invariantes de diseño y auditoría de archivos de 444. Sin predicciones del lector."""

import json
import unittest
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np

from banco444 import (
    FRAMES,
    GROUPS,
    LIMITS,
    ROOT,
    design,
    labels,
    paired,
    validate,
    verify_identity,
)
from pixeles444 import summarize

HERE = Path(__file__).resolve().parent


class Design444(unittest.TestCase):
    def test_balanced_hands(self):
        seeds = [s for ids in GROUPS.values() for s in ids]
        self.assertEqual(len(seeds), 88)
        self.assertEqual(len(set(seeds)), 88)
        for tag, ids in GROUPS.items():
            rows = [design(s) for s in ids]
            self.assertEqual({r["tag"] for r in rows}, {tag})
            self.assertEqual({r["limit"] for r in rows}, set(LIMITS))
            for band, (start, end) in enumerate(FRAMES):
                selected = [r for r in rows if r["band"] == band]
                self.assertEqual(len(selected), len(rows) // 4)
                self.assertTrue(
                    all(start <= round(r["goal"] * 30) <= end for r in selected)
                )
                for factor in ("light", "motion", "contrast", "arm", "family", "crf"):
                    counts = Counter(r[factor] for r in selected)
                    self.assertEqual(sorted(counts.values()), [len(rows) // 8] * 2)
                self.assertTrue(all(r["arm"] & 1 == 0 for r in selected))

    def test_flat_is_not_a_crossing(self):
        self.assertEqual(list(labels(None).values()), [None] * 71)
        self.assertEqual(labels(np.zeros(301)), labels(None))
        y = np.minimum(np.arange(301) / 200, 0.885)
        self.assertEqual(labels(y)["88.5"], 177 / 30)
        self.assertIsNone(labels(y)["89.0"])
        self.assertIsNone(labels(y)["90.0"])
        self.assertEqual(labels(np.minimum(np.arange(301) / 200, 1))["90.0"], 6.0)
        with self.assertRaises(AssertionError):
            labels(np.full(301, np.nan))

    def test_pairing_does_not_mix_neighbors(self):
        rows = [
            {"case": c, "seed": s, "neighbor": n}
            for c in ("llega", "nula", "detenida")
            for s in (5, 6)
            for n in (False, True)
        ]
        for i, j in paired(rows):
            self.assertEqual(rows[i]["neighbor"], rows[j]["neighbor"])
            self.assertEqual(rows[i]["seed"], rows[j]["seed"])
            self.assertEqual((rows[i]["case"], rows[j]["case"]), ("llega", "detenida"))
        with self.assertRaises(AssertionError):
            paired(rows + rows[:1])

    def test_pixel_summary(self):
        z = json.loads((HERE / "Pixeles444.json").read_text())
        self.assertEqual(len(z["pairs"]), 88 * 7)
        for k, v in z["summary"].items():
            if k == "proof":
                continue
            tag, change, arm = k.split("/")
            group = [
                r
                for r in z["pairs"]
                if r["tag"] == tag
                and r["change"] == change
                and str(r["case" if change == "neighbor" else "neighbor"]) == arm
            ]
            self.assertEqual(len(group), len(GROUPS[tag]))
            self.assertEqual(summarize(group), v)
            self.assertTrue(all(r["seed"] in GROUPS[tag] for r in group))
        self.assertTrue(
            all(not r["sameMovie"] for r in z["pairs"] if r["change"] == "neighbor")
        )
        self.assertTrue(
            all(not r["sameMovie"] for r in z["pairs"] if r["tag"] != "desarrollo")
        )


@unittest.skipUnless((ROOT / "meta").is_dir(), "Requiere MP4 locales")
class Clips444(unittest.TestCase):
    def test_intervention_and_origins(self):
        verify_identity()
        z = json.loads((HERE / "Pixeles444.json").read_text())
        h = sha256()
        seen = set()
        for seeds in GROUPS.values():
            for seed in seeds:
                h.update((ROOT / f"meta/{seed}.json").read_bytes())
                rows = validate(seed)
                self.assertEqual(len({x["raw"] for x in rows}), 6)
                self.assertEqual(len({x["feed"] for x in rows}), 6)
                self.assertFalse(seen.intersection(x["sha"] for x in rows))
                seen.update(x["sha"] for x in rows)
                for x in rows:
                    self.assertEqual(x["start"] * 30, round(x["start"] * 30))
                    if x["case"] == "nula":
                        self.assertEqual(x["latent"], [0] * 38)
                        continue
                    for level, sec in x["crossings"].items():
                        y = np.asarray(x["recovery"])
                        first = np.flatnonzero(y >= float(level) / 100 - 1e-10)
                        self.assertEqual(
                            sec, float(first[0]) / 30 if len(first) else None
                        )
                    # La trayectoria histórica se expresa como déficit de color.
                    expected = np.interp(
                        0.5 + 0.25 * np.arange(38), np.arange(301) / 30, 1 - y
                    )
                    np.testing.assert_allclose(x["latent"], expected, atol=1e-7)
        self.assertEqual(len(seen), 527)
        self.assertEqual(h.hexdigest(), z["summary"]["proof"])


if __name__ == "__main__":
    unittest.main()
