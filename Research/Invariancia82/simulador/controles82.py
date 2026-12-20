"""Pruebas rápidas de orden, dosis, sincronía, perfiles y sello de evidencia."""

import json
import unittest
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np

import desafio82
from peliculas82 import ROOT, SETS, design, series, sim


class Design(unittest.TestCase):
    def test_balanced_challenge(self):
        counts = Counter()
        for seed in desafio82.SEEDS:
            camera, tissue, _, T, pulse = desafio82.design(seed)
            counts[camera, tissue > 1, 4 if T < 6 else 6 if T < 8 else 8] += 1
            self.assertTrue(4 <= T < 9.5 and 0 < pulse[0] < pulse[0] + pulse[1] <= 10)
        self.assertEqual(len(counts), 12)
        self.assertEqual(set(counts.values()), {2})
        self.assertTrue(set(desafio82.SEEDS).isdisjoint(set().union(*SETS.values())))

    def test_camera_and_amplitude(self):
        cells = Counter()
        for seed in SETS["prueba"]:
            camera, tissue, exposure, *_ = design("prueba", seed)
            cells[camera, tissue, exposure] += 1
        self.assertEqual(len(cells), 30)
        self.assertEqual(set(cells.values()), {2})
        for seed in SETS["testigo"]:
            self.assertEqual(design("testigo", seed)[1:3], (1.0, 1.0))
        subset = Counter()
        for seed in SETS["ajuste"]:
            if (seed - SETS["ajuste"].start) % 45 < 20:
                camera, tissue, *_ = design("ajuste", seed)
                subset[camera, tissue > 1.0] += 1
        self.assertEqual(len(subset), 4)
        self.assertEqual(set(subset.values()), {10})

    def test_bands(self):
        seen = set()
        for group, seeds in SETS.items():
            bins = Counter()
            for seed in seeds:
                self.assertNotIn(seed, seen)
                seen.add(seed)
                camera, A, E, (x, y), base, length, amount = design(group, seed)
                self.assertTrue(1.25 <= x < 4 and 4 <= y < 9.5)
                self.assertTrue(0 < base < base + length <= 10)
                self.assertTrue(0.11 <= amount <= 0.31)
                bins[camera, 4 if y < 6 else 6 if y < 8 else 8] += 1
            self.assertEqual(len(bins), 6)
            self.assertEqual(set(bins.values()), {len(seeds) // 6})
        self.assertEqual(len(seen), 210)

    def test_curves(self):
        for group, seeds in SETS.items():
            for seed in [seeds[0], seeds[-1]]:
                curves = []
                for j, (r, h, _, _) in enumerate(series(group, seed)):
                    t = np.arange(-round(30 * r["start"]), 301) / 30
                    y, ix, w, d, T = sim.fields(h, r, t)
                    self.assertEqual(j in (0, 2, 6, 7), T is not None)
                    if T:
                        self.assertTrue(np.all(d[t < T - 1e-7] > 0.10))
                        self.assertLessEqual(
                            abs(t[np.flatnonzero(d <= 0.100000001)[0]] - T),
                            1 / 30 + 1.0e-6,
                        )
                    elif j != 4:
                        self.assertGreater(d.min(), 0.10)
                    if j in (8, 9):
                        for old, new in zip(curves[3], (y, ix, w, d), strict=True):
                            np.testing.assert_array_equal(old, new)
                    if j in (6, 7):
                        base = curves[2 * (j - 6)]
                        np.testing.assert_array_equal(base[0][t <= T], y[t <= T])
                        self.assertGreater(np.max(abs(base[3] - d)), 0.001)
                    curves.append((y, ix, w, d))
                self.assertEqual(len(curves), 10)

    def test_final(self):
        path = Path(__file__).resolve().parent / "Integridad.json"
        if not path.exists():
            self.skipTest("Auditoría no publicada todavía")
        info = json.loads(path.read_text())
        for group, seeds in SETS.items():
            report = info["groups"][group]
            self.assertEqual(report["hands"], len(seeds))
            self.assertEqual(
                report["manifest"],
                sha256((ROOT / f"{group}.json").read_bytes()).hexdigest(),
            )
            for j in (1, 3, 6, 7, 8, 9):
                self.assertEqual(report[str(j)]["early"], 0)

    def test_challenge_and_previous_pairs(self):
        if not desafio82.REPORT.exists():
            self.skipTest("Desafío pendiente")
        report = desafio82.read(desafio82.REPORT)
        self.assertEqual(
            report["manifest"], sha256((ROOT / "desafio.json").read_bytes()).hexdigest()
        )
        prior = ROOT.parent / "r81" / "pareado"
        if not prior.is_dir():
            self.skipTest("Banco pareado 81 no disponible")
        previous = []
        for group in ("prueba", "testigo"):
            for file in (prior / group).glob("[0-9]*.json"):
                previous.extend(desafio82.read(file))
        self.assertEqual(len(previous), 320)
        current = []
        for group in (*SETS, "desafio"):
            current.extend(desafio82.read(ROOT / f"{group}.json"))
        self.assertEqual(len(current), 2244)
        for field in ("seed", "key", "sha"):
            self.assertTrue(
                {r[field] for r in previous}.isdisjoint(r[field] for r in current)
            )


if __name__ == "__main__":
    unittest.main()
