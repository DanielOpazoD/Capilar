"""Pruebas en directorios temporales, sin abrir las reservas."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import banco637 as b


class Design(unittest.TestCase):
    def test_no_shared_families(self):
        self.assertEqual(
            b.EXAM, {"e642": (10_000_000, 2048), "f642": (10_100_000, 2048)}
        )
        self.assertEqual(set(b.DEV), {"j636", "k636", "d630"})
        self.assertEqual(
            b.CONFIRM, {"g643": (10_200_000, 2048), "h643": (10_300_000, 2048)}
        )
        self.assertEqual(len(b.PLAN), 21)
        with patch.dict(b.prior.SPLITS), patch.dict(b.prior.PLAN):
            b.register()
            b.register()
            for split, (start, count) in b.SPLITS.items():
                self.assertLessEqual(start + count, 10_400_000)
                self.assertEqual(count % 64, 0)
                for light in b.CAMERAS:
                    self.assertEqual(b.PLAN[split + light], (start, count, "mixto"))
            for first in [9_300_000, 9_501_000, 10_001_000, 10_201_000]:
                with (
                    patch.dict(b.SPLITS, {"test": (first, 32)}),
                    self.assertRaises(ValueError),
                ):
                    b.register()

    def test_development_never_writes_old_cache(self):
        with self.assertRaises(ValueError):
            b.prepare("j636", "cache")
        with self.assertRaises(ValueError):
            b.restore("e642")
        with self.assertRaises(ValueError):
            next(b.blocks("h635base"))
        with self.assertRaises(ValueError):
            b.rows("e630deriva")
        with self.assertRaises(ValueError):
            b.cached("f630tono")


class Synthetic(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.source, self.target = root / "old", root / "new"
        split = {"test": (12_500_000, 2)}
        plan = {"test" + k: (*split["test"], "mixto") for k in b.CAMERAS}
        for p in [
            patch.object(b, "WORK", self.target),
            patch.object(b.prior, "WORK", self.source),
            patch.dict(b.DEV, split),
            patch.dict(b.SPLITS, split),
            patch.dict(b.PLAN, plan),
            patch.dict(b.prior.SPLITS),
            patch.dict(b.prior.PLAN),
        ]:
            p.start()
            self.addCleanup(p.stop)
        b.register()
        b.prior.generate("test", work=self.source, workers=1)
        for bank in plan:
            for suffix in ("ref625", "625", "631"):
                np.savez(self.source / f"{bank}_{suffix}.npz", t=np.arange(16))

    def test_round_trip_and_no_label_dependency(self):
        b.restore("test", workers=1)
        self.assertFalse(list(self.target.glob("*.json")))
        self.assertFalse(list(self.target.glob("*.npz")))
        for light in b.CAMERAS:
            name = "test" + light
            self.assertEqual(len(b.rows(name)), 16)
            self.assertEqual(len(b.cached(name)), 3)
            (self.source / (name + ".json")).unlink()
            old = b.prior.blocks(name, 5, self.source)
            new = list(b.blocks(name, 5))
            self.assertEqual([len(batch[0]) for batch in new], [5, 5, 5, 1])
            for left, right in zip(old, new, strict=True):
                for a, c in zip(left, right, strict=True):
                    np.testing.assert_array_equal(a, c)

    def test_changed_label_prevents_publication(self):
        path = self.source / "testtono.json"
        path.write_text(json.dumps(b.rows("testtono")[::-1]))
        with self.assertRaises(ValueError):
            b.rows("testtono")
        with self.assertRaisesRegex(ValueError, "testtono.json"):
            b.restore("test", workers=1)
        self.assertFalse(list(self.target.rglob("raw*.npz")))

    def test_bad_cached_length(self):
        np.savez(self.source / "testbase_631.npz", t=np.arange(15))
        with self.assertRaises(ValueError):
            b.cached("testbase")

    def test_new_series_use_only_the_new_root(self):
        with patch.dict(b.DEV, {}, clear=True):
            with self.assertRaises(FileNotFoundError):
                b.rows("testbase")
            with self.assertRaises(FileNotFoundError):
                b.cached("testbase")


if __name__ == "__main__":
    unittest.main()
