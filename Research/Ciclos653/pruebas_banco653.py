"""Verifica el banco en datos pequeños sin consultar las nuevas réplicas."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from huella647 import spatial

import banco653 as b


class Design(unittest.TestCase):
    def test_three_stages_and_no_training_overlap(self):
        self.assertEqual(set(b.DEV), {"e651", "f651", "g652", "h652"})
        self.assertEqual(set(b.EXAM), {"e658", "f658"})
        self.assertEqual(set(b.CONFIRM), {"g659", "h659"})
        self.assertEqual(len(b.PLAN), 24)
        seen = set(range(12_000_000, 12_050_000))
        for name, (start, count) in b.SPLITS.items():
            if name not in b.DEV:
                self.assertGreater(start, 12_500_000)
            self.assertEqual(count, 2048)
            self.assertEqual(start % 8, 0)
            values = set(range(start, start + count))
            self.assertTrue(seen.isdisjoint(values))
            seen.update(values)
            for c in b.CAMERAS:
                self.assertEqual(b.PLAN[name + c], (start, count, "mixto"))
                self.assertEqual(
                    b._source(name + c), b.prior.WORK if name in b.DEV else b.WORK
                )

    def test_registration_detects_overlap(self):
        with patch.dict(b.raw.PLAN), patch.dict(b.raw.SPLITS):
            b.register()
            b.register()
            for seed in [9_300_000, 10_300_125, 11_550_130, 12_049_999, 12_649_990]:
                with (
                    patch.dict(b.SPLITS, {"test": (seed, 64)}),
                    self.assertRaises(ValueError),
                ):
                    b.register()
                self.assertNotIn("test", b.raw.SPLITS)

    def test_invalid_request_has_no_side_effects(self):
        with self.assertRaises(ValueError):
            b.reference("f651base")
        with self.assertRaises(ValueError):
            b.restore("e658")
        with self.assertRaises(ValueError):
            next(b.blocks("e649base"))
        for names in (["inexistente"], [], ["e658", "e658"]):
            with self.assertRaises(ValueError):
                b.prepare(names)


class TemporaryBank(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.old, self.new = root / "old", root / "new"
        split = {"mini": (14_300_000, 2)}
        plan = {"mini" + k: (*split["mini"], "mixto") for k in b.CAMERAS}
        for ctx in [
            patch.object(b, "WORK", self.new),
            patch.object(b.prior, "WORK", self.old),
            patch.dict(b.DEV, split),
            patch.dict(b.SPLITS, split),
            patch.dict(b.PLAN, plan),
            patch.dict(b.raw.SPLITS),
            patch.dict(b.raw.PLAN),
        ]:
            ctx.start()
            self.addCleanup(ctx.stop)
        b.register()
        b.raw.generate("mini", work=self.old, workers=1)

    def test_recovered_observations_and_order(self):
        b.restore("mini", workers=1)
        self.assertFalse(list(self.new.glob("*.json")))
        for c in b.CAMERAS:
            key = "mini" + c
            self.assertEqual(len(b.rows(key)), 16)
            (self.old / (key + ".json")).unlink()
            batches = list(b.blocks(key, size=5))
            self.assertEqual([len(x[0]) for x in batches], [5, 5, 5, 1])
            for a, batch in zip(b.raw.blocks(key, 5, self.old), batches, strict=True):
                for x, y in zip(a, batch, strict=True):
                    np.testing.assert_array_equal(x, y)

    def test_wrong_metadata_and_permuted_labels(self):
        p = self.old / "minitono.json"
        data = p.read_bytes()
        p.write_text(json.dumps(b.rows("minitono")[::-1]))
        with self.assertRaises(ValueError):
            b.rows("minitono")
        with self.assertRaisesRegex(ValueError, "minitono.json"):
            b.restore("mini", workers=1)
        p.write_bytes(data)
        (self.old / "mini_camara.json").write_text("[]")
        with self.assertRaisesRegex(ValueError, "mini_camara.json"):
            b.restore("mini", workers=1)
        self.assertFalse(list(self.new.rglob("raw*.npz")))

    def test_cache_order_spatial_and_excluded_heads(self):
        z, _, _ = next(b.raw.blocks("minibase", 16, self.old))
        s = spatial(z)
        for i, name in enumerate(["ref625", "625", "631", "638", "645"]):
            np.savez(
                self.old / f"minibase_{name}.npz",
                t=np.full(16, i),
                controlTime=np.ones(16),
                pairedScore=np.ones(16),
            )
        path = self.old / "minibase_spatial.npy"
        np.save(path, s)
        a, f, g, h, k, features = b.cached("minibase")
        self.assertEqual([p["t"][0] for p in (a, f, g, h, k)], list(range(5)))
        self.assertIn("controlTime", h)
        self.assertEqual(set(k), {"t"})
        np.testing.assert_array_equal(features, s)
        for invalid in (s[:-1], s[:, :48], np.full_like(s, np.nan)):
            np.save(path, invalid)
            with self.assertRaises(ValueError):
                b.cached("minibase")
        np.save(path, s)
        np.savez(self.old / "minibase_645.npz", t=np.zeros(15))
        with self.assertRaises(ValueError):
            b.cached("minibase")


if __name__ == "__main__":
    unittest.main()
