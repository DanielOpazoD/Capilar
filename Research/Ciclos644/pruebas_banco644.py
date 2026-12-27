"""Verificación sin abrir las réplicas ni calcular métricas de rendimiento."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import banco644 as b


class Design(unittest.TestCase):
    def test_separate_development_selection_and_confirmation(self):
        self.assertEqual(set(b.DEV), {"e642", "f642", "g643", "h643"})
        self.assertEqual(
            b.EXAM, {"e649": (10_900_000, 2048), "f649": (11_000_000, 2048)}
        )
        self.assertEqual(
            b.CONFIRM, {"g650": (11_100_000, 2048), "h650": (11_200_000, 2048)}
        )
        self.assertEqual(len(b.PLAN), 24)
        with patch.dict(b.raw.SPLITS), patch.dict(b.raw.PLAN):
            b.register()
            b.register()
            for part, (start, count) in b.SPLITS.items():
                self.assertEqual(start % 8, 0)
                self.assertEqual(count % 64, 0)
                for suffix in b.CAMERAS:
                    name = part + suffix
                    self.assertEqual(b.raw.PLAN[name], (start, count, "mixto"))
                    root = b.previous.WORK if part in b.DEV else b.WORK
                    self.assertEqual(b._source(name), root)
            for seed in (9_300_005, 9_400_007, 10_000_008, 10_899_992, 11_200_010):
                with (
                    patch.dict(b.SPLITS, {"test": (seed, 32)}),
                    self.assertRaises(ValueError),
                ):
                    b.register()

    def test_no_writing_development_references(self):
        with self.assertRaises(ValueError):
            b._reference("g643base")
        with self.assertRaises(ValueError):
            b.restore("f649")
        with self.assertRaises(ValueError):
            next(b.blocks("e642otro"))
        for names, workers in ((["e649", "e649"], 1), (["e649"], 0)):
            with self.assertRaises(ValueError):
                b.prepare(names, "cache", workers)

    def test_single_torch_thread_after_imports(self):
        import torch

        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        b._threads()
        self.assertEqual(torch.get_num_threads(), 1)


class Regeneration(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name)
        self.old, self.new = base / "old", base / "new"
        part = {"mini": (12_700_000, 2)}
        plans = {"mini" + k: (*part["mini"], "mixto") for k in b.CAMERAS}
        for p in (
            patch.object(b, "WORK", self.new),
            patch.object(b.previous, "WORK", self.old),
            patch.dict(b.DEV, part),
            patch.dict(b.SPLITS, part),
            patch.dict(b.PLAN, plans),
            patch.dict(b.raw.SPLITS),
            patch.dict(b.raw.PLAN),
        ):
            p.start()
            self.addCleanup(p.stop)
        b.register()
        b.raw.generate("mini", work=self.old, workers=1)
        for bank in plans:
            for i, key in enumerate(("ref625", "625", "631", "638")):
                np.savez(self.old / f"{bank}_{key}.npz", t=np.full(16, i))

    def test_reproduce_observations_but_read_cache_only_from_history(self):
        b.restore("mini", workers=1)
        self.assertFalse(list(self.new.glob("*.json")))
        self.assertFalse(list(self.new.glob("*.npz")))
        for suffix in b.CAMERAS:
            bank = "mini" + suffix
            self.assertEqual([p["t"][0] for p in b.cached(bank)], [0, 1, 2, 3])
            self.assertEqual(len(b.rows(bank)), 16)
            (self.old / (bank + ".json")).unlink()
            batches = list(b.blocks(bank, 6))
            self.assertEqual([len(z) for z, _, _ in batches], [6, 6, 4])
            original = b.raw.blocks(bank, 6, self.old)
            for a, c in zip(original, batches, strict=True):
                for x, y in zip(a, c, strict=True):
                    np.testing.assert_array_equal(x, y)

    def test_incompatible_label_or_optical_metadata(self):
        path = self.old / "minitono.json"
        origin = path.read_bytes()
        path.write_text(json.dumps(b.rows("minitono")[::-1]))
        with self.assertRaises(ValueError):
            b.rows("minitono")
        with self.assertRaisesRegex(ValueError, "minitono.json"):
            b.restore("mini", workers=1)
        path.write_bytes(origin)
        (self.old / "mini_camara.json").write_text("[]")
        with self.assertRaisesRegex(ValueError, "mini_camara.json"):
            b.restore("mini", workers=1)
        self.assertFalse(list(self.new.rglob("raw*.npz")))

    def test_no_partial_publication_with_missing_cache_rows(self):
        np.savez(self.old / "minideriva_638.npz", t=np.ones(15))
        with self.assertRaisesRegex(ValueError, "Caché incompleta"):
            b.restore("mini", workers=1)
        self.assertFalse(list(self.new.rglob("raw*.npz")))


if __name__ == "__main__":
    unittest.main()
