"""Pruebas del cálculo óptico con señales inventadas, sin usar exámenes ni pesos."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import datos602
import numpy as np

import optica659 as optics


def artificial(seed):
    rng = np.random.default_rng(seed)
    z = rng.normal(0, 0.1, (8, 121, 21, 3)).astype("f")
    q = np.zeros(z.shape[:-1], "f")
    pos = np.full((len(z), 121, 2), np.nan, "f")
    return z, q, pos


def fake_rows(seed, origin):
    return [{"grupo": seed, "caso": k, "origen": origin} for k in optics.CASES]


class OpticsTests(unittest.TestCase):
    def test_generator_matches_original_for_both_tonal_regimes(self):
        chosen = {}
        for seed in range(700, 800):
            chosen.setdefault(optics.generator(seed), seed)
        self.assertEqual(len(chosen), 4)
        for seed in chosen.values():
            original = datos602.family("general", seed)
            actual, code = optics.truth(seed)
            self.assertEqual(code, optics._digest(np.stack([r[3] for r in original])))
            self.assertEqual(actual.shape, (8, 101, 13, 3))
            self.assertFalse(np.any(actual[2:6]))
            self.assertTrue(np.any(actual[0]))

    def test_asymmetric_center_and_spatial_detail(self):
        ideal = np.zeros((2, 101, 13, 3))
        measured = ideal.copy()
        measured[0] = 2
        measured[1, 81:, 0] = 1
        measured[1, 81:, 1] = -1
        errors = optics.errors(measured, ideal)
        np.testing.assert_allclose(errors[0, :, :3], [[2, 2, 0]] * 3)
        np.testing.assert_equal(errors[1, 1], 0)
        np.testing.assert_allclose(errors[1, 2, :3], [40 / 273, 0, 40 / 273])
        np.testing.assert_allclose(errors[1, 2, 3:5], [20 / 21] * 2)
        np.testing.assert_equal(errors[1, 2, 5:], 0)
        self.assertTrue(np.all(errors[:, :, 1] <= errors[:, :, 0]))
        with self.assertRaises(ValueError):
            optics.errors(measured[:, :, :12], ideal)

    def test_raw_and_centered_channels(self):
        z, q, pos = artificial(8)
        z.fill(2)
        z[:, :, 13:] = 999
        z[:, 20:, :13] = 3
        target = np.ones((8, 101, 13, 3))

        def maps(*args, device):
            self.assertEqual(device, "cpu")
            return 2 * target, target

        scores = optics._batch((z, q, pos), target, maps, "cpu")
        np.testing.assert_equal(scores[0, :, 0, 0], [2, 0, 1, 0])

    def test_pairing_filter_and_batches(self):
        ids = [701, 705]
        a, b, c = (artificial(i) for i in (701, 703, 705))
        labels = (
            fake_rows(ids[0], "general")
            + fake_rows(703, "copias")
            + fake_rows(ids[1], "general")
        )
        digests = [optics._digest(x[0]) for x in (a, c)]
        ideal = np.zeros((2, 8, 101, 13, 3))
        ideal[1, 0] = 3
        ref = (ideal, digests)
        seen = []

        def maps(z, q, pos, device):
            seen.append(len(z))
            return (np.zeros((len(z), 101, 13, 3)),) * 2

        scores = optics.measure("sbase", ids, ref, labels, [a, b, c], maps, batch=3)
        self.assertEqual(seen, [3, 3, 2] * 2)
        self.assertEqual(scores.shape, (2, 8, 4, 3, 16))
        self.assertEqual(scores[1, 0, 2, 0, 0], 3)
        with self.assertRaises(ValueError):
            optics.measure("sbase", ids, ref, labels, [c, b, a], maps)
        with self.assertRaises(ValueError):
            optics.measure("sbase", ids, ref, labels, [a, b], maps)
        with self.assertRaises(ValueError):
            optics.measure("sbase", ids, ref, labels[::-1], [a, b, c], maps)

    def test_toy_end_to_end(self):
        # Una etapa inventada con dos réplicas de una familia cada una.
        mock = SimpleNamespace(
            CAMERAS=("base", "tono", "deriva"),
            rows=lambda name: fake_rows(int(name[0]), "general"),
            blocks=lambda name, size: [artificial(int(name[0]))],
        )

        def maps(z, q, pos, device):
            regional = np.zeros((len(z), 101, 13, 3))
            return regional + 0.1, regional

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "optica").mkdir()
            for i in (5, 7):
                source = artificial(i)
                path = optics._cache(root, str(i))
                np.savez(
                    path,
                    seeds=[i],
                    digest=[optics._digest(source[0])],
                    target=np.zeros((1, 8, 101, 13, 3), "f"),
                )
            with (
                patch.object(optics, "WORK", root),
                patch.object(optics, "STAGES", {123: {"5": (5, 1), "7": (7, 1)}}),
                patch.object(optics, "seeds", lambda seed, n: [seed]),
                patch.object(optics, "banco653", mock),
                patch.dict(sys.modules, {"inferir654": SimpleNamespace(maps=maps)}),
            ):
                path = optics.evaluate(123)
            self.assertEqual(path.name, "Optica123.csv")
            with path.open() as f:
                records = list(csv.DictReader(f))
            self.assertEqual(len(records), 3 * 9 * 3 * 4)
            for row in records:
                self.assertEqual(row["familias"], "2")
                self.assertEqual(row["tomas"], "16" if row["caso"] == "todas" else "2")
                if row["metodo"] == "regional":
                    for suffix in ("", "Inf95", "Sup95"):
                        self.assertAlmostEqual(
                            float(row["deltaSitioControl" + suffix]), -0.1
                        )


if __name__ == "__main__":
    unittest.main()
