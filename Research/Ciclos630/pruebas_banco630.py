"""Contratos de las observaciones sintéticas. No se requieren los exámenes."""

import json
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from adversario618 import adapt

import banco630 as bank


class Design(unittest.TestCase):
    def test_no_reuse_and_balanced_origins(self):
        from banco627 import PLAN as plan627
        from banco629 import PLAN as plan629

        used = set()
        for first, n, _ in (*plan627.values(), *plan629.values()):
            used.update(range(first, first + n))
        # Incluye el bloque del estrés de 629 y el espacio de entrenamiento 631.
        used.update(range(8260000, 8260128))
        used.update(range(8900000, 8950000))
        self.assertEqual(len(bank.PLAN), 9)
        for split, (first, n) in bank.SPLITS.items():
            ids = set(range(first, first + n))
            self.assertTrue(ids.isdisjoint(used))
            used.update(ids)
            self.assertEqual(first % 8, 0)
            self.assertEqual(n % 64, 0)
            for name in bank.CAMERAS:
                self.assertEqual(bank.PLAN[split + name][:2], (first, n))
            for j in range(8):
                counts = Counter(
                    bank.origin(first, s) for s in range(first + j, first + n, 8)
                )
                self.assertEqual(
                    counts,
                    {
                        "general": 3 * n // 64,
                        "otrasLuces": 4 * n // 64,
                        "copias": n // 64,
                    },
                )

    def test_field_varies_independently_of_scene(self):
        rng = np.random.default_rng(55)
        z = rng.standard_normal((8, 121, 21, 3)).astype("f")
        z[3] = z[0]
        before = z.copy()
        gain, desc = bank.field(8850615)
        out, result = bank.derive(z, 8850615)
        self.assertEqual(desc, result)
        self.assertEqual(gain.shape, (101, 21, 3))
        np.testing.assert_array_equal(before, z)
        np.testing.assert_array_equal(out[3], out[0])
        np.testing.assert_array_equal(out[:, :21], z[:, :21])
        for i in range(8):
            np.testing.assert_allclose(out[i, 20:] - z[i, 20:], gain, atol=5e-7, rtol=0)
        probes = [bank.field(i)[1] for i in range(8850600, 8850730)]
        self.assertEqual(
            {m["perfil"] for m in probes},
            {"centro", "periferia", "lateral", "uniforme"},
        )
        self.assertEqual({m["transitoria"] for m in probes}, {False, True})
        directions = np.asarray([m["direccion"] for m in probes])
        self.assertTrue(np.any(directions[:, 0] * directions[:, 1] > 0))
        self.assertTrue(np.any(directions[:, 0] * directions[:, 1] < 0))
        with self.assertRaises(ValueError):
            bank.derive(z[:7], 8850615)

    def test_three_cameras_one_family(self):
        first = 8850400
        s = next(
            i for i in range(first, first + 64) if bank.origin(first, i) == "copias"
        )
        rows, meta, data, tone, drift = bank._simulate((first, s))
        self.assertEqual(rows[3]["caso"], "copia")
        np.testing.assert_array_equal(tone, adapt(data["z"], s).astype("f"))
        for x in [*data.values(), tone, drift]:
            np.testing.assert_array_equal(x[0], x[3])
        for x in [tone, drift]:
            np.testing.assert_array_equal(x[:, :21], data["z"][:, :21])
            self.assertTrue(np.any(x[:, 21:] != data["z"][:, 21:]))
        self.assertEqual(meta, bank.field(s)[1])


class BankFiles(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.context = patch.dict(
            bank.PLAN, {"test" + name: (8850400, 2, "mixto") for name in bank.CAMERAS}
        )
        self.context.start()
        self.addCleanup(self.context.stop)
        split = patch.dict(bank.SPLITS, {"test": (8850400, 2)})
        split.start()
        self.addCleanup(split.stop)
        bank.generate("test", work=self.work, workers=1)

    def test_no_dependency_on_labels_and_partial_batch(self):
        self.assertEqual(len(bank.verify("test", self.work)), 16)
        (self.work / "testbase.json").unlink()
        (self.work / "test_camara.json").unlink()
        batches = list(bank.blocks("testbase", 5, self.work))
        self.assertEqual([len(item[0]) for item in batches], [5, 5, 5, 1])
        with self.assertRaises(ValueError):
            list(bank.blocks("testbase", 0, self.work))
        with self.assertRaises(KeyError):
            list(bank.blocks("desconocida", 8, self.work))

    def test_labels_swapped(self):
        p = self.work / "testtono.json"
        p.write_text(json.dumps(json.loads(p.read_text())[::-1]))
        with self.assertRaises(ValueError):
            bank.verify("test", self.work)

    def test_same_control_error_in_all_cameras(self):
        for camera in bank.CAMERAS:
            path = self.work / f"test{camera}.json"
            labels = json.loads(path.read_text())
            labels[2]["caso"] = "reflejo"
            path.write_text(json.dumps(labels))
        with self.assertRaisesRegex(ValueError, "control incompatible"):
            bank.verify("test", self.work)

    def test_forbidden_or_malformed_data(self):
        p = self.work / "testbase/raw00000.npz"
        with np.load(p) as file:
            x = dict(file)
        np.savez(p, **x, grupo=np.zeros(16))
        with self.assertRaises(ValueError):
            list(bank.blocks("testbase", work=self.work))
        x["pos"][0] = np.nan
        np.savez(p, **x)
        self.assertTrue(
            np.isnan(next(bank.blocks("testbase", work=self.work))[2][0]).all()
        )
        x["pos"][0, 0, 0] = 1
        np.savez(p, **x)
        with self.assertRaises(ValueError):
            list(bank.blocks("testbase", work=self.work))
        p.unlink()
        with self.assertRaises(ValueError):
            list(bank.blocks("testbase", work=self.work))

    def test_modified_signal(self):
        p = self.work / "testderiva/raw00000.npz"
        with np.load(p) as file:
            x = dict(file)
        x["z"][1, -1, 0, 0] += 0.02
        np.savez(p, **x)
        with self.assertRaises(AssertionError):
            bank.verify("test", self.work)


if __name__ == "__main__":
    unittest.main()
