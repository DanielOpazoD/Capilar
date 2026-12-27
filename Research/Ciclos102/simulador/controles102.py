"""Pruebas de la asignación y de publicación. No se leen predicciones."""

import unittest
from collections import Counter
from hashlib import sha256
from itertools import chain

import numpy as np
import peliculas82 as base

from integridad102 import design, read
from sets102 import SETS, C


class Banks(unittest.TestCase):
    def test_plan(self):
        seeds = design()
        self.assertEqual(len(seeds), 336)
        for k, groups in SETS.items():
            self.assertEqual(list(groups), ["prueba", "testigo"])
            n = 48 if k == "107" else 24
            for values in groups.values():
                self.assertEqual(len(values), n)
        self.assertEqual(len(set().union(*SETS["107"].values())), 96)

    def test_other_groups(self):
        seeds = set().union(*(a for g in SETS.values() for a in g.values()))
        self.assertTrue(seeds.isdisjoint(range(4700001, 4700097)))
        self.assertTrue(seeds.isdisjoint(range(4500001, 4500193)))

    def test_exposures(self):
        for k, groups in SETS.items():
            base.SETS = groups
            collection = Counter()
            for seed in groups["prueba"]:
                camera, _, exposure, *_ = base.design("prueba", seed)
                collection[camera, exposure] += 1
            counts = [6, 6, 6, 3, 3] if k == "107" else [3] * 4
            self.assertEqual(
                collection,
                Counter(
                    {
                        (camera, exposure): n
                        for camera in ("examen", "replica")
                        for exposure, n in zip((0.88, 1.16, 1.48, 1.80, 2.10), counts)
                    }
                ),
            )

    def test_ready(self):
        seen = set()
        for k, groups in SETS.items():
            root = C / k
            if not (root / "ready.json").exists():
                self.skipTest(f"{k} pendiente")
            doc = read(root / "ready.json")
            self.assertEqual(doc["cycle"], int(k))
            self.assertEqual(doc["videos"], 10 * doc["hands"])
            self.assertEqual(doc["videos"], doc["raw"])
            for file, digest in doc["sha256"].items():
                self.assertEqual(sha256((root / file).read_bytes()).hexdigest(), digest)
            batch = list(chain.from_iterable(read(root / f"{g}.json") for g in groups))
            self.assertEqual(len(batch), doc["raw"])
            wanted = [r["key"] for r in batch]
            self.assertTrue(seen.isdisjoint(wanted))
            self.assertEqual(
                set(wanted), {p.stem for p in (root / "raw").glob("*.npz")}
            )
            with np.load(root / "referencia.npz", allow_pickle=False) as f:
                self.assertEqual(f["keys"].tolist(), wanted)
                self.assertEqual(f["d"].shape, (len(wanted), 38))
                self.assertEqual(f["d"].dtype, np.float32)
            seen.update(wanted)
        self.assertEqual(len(seen), 3360)


if __name__ == "__main__":
    unittest.main()
