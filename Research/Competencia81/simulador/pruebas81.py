"""Controles de integridad en el simulador. No se ejecuta el lector."""

import json
import unittest
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import banco81 as experiment
import escuela_video81 as expanded
import inversion81 as flipped
from auditar81 import prior


class TestSim(unittest.TestCase):
    def test_schedule(self):
        with patch.dict(experiment.SETS, expanded.GROUPS):
            self.check_groups()

    def check_groups(self):
        for group, seeds in experiment.SETS.items():
            counts = Counter(experiment.factors(group, s) for s in seeds)
            if group == "testigo":
                self.assertEqual(
                    counts, {("examen", 1.0, 1.0): 30, ("replica", 1.0, 1.0): 30}
                )
            else:
                self.assertEqual(len(counts), 30)
                self.assertEqual(set(counts.values()), {2})

    def test_inversion(self):
        for seed in flipped.SEEDS:
            design = [flipped.condition(seed, j) for j in range(6)]
            self.assertEqual(len({e for _, _, e in design}), 1)
            self.assertEqual(
                [x[1] == 1.0 for x in design], [True, False, True, False, False, False]
            )

    def test_signal(self):
        for family, seed in [
            (experiment.series("ajuste", 3650001), 3650001),
            (experiment.series("prueba", 3660031), 3660031),
            (flipped.series("inversion", 3662014), 3662014),
        ]:
            count = 0
            for r, h, stage, amp in family:
                ix, c, shine = h.layers[h.target]
                old = h.gain
                t = np.arange(-round(r["start"] * 30), 301) / 30
                expected = experiment.banco.sim.fields(h, r, t)

                def check(hand, cfg, dest, camera, fields):
                    np.testing.assert_array_equal(
                        hand.gain, old * np.float32(r["exposure81"])
                    )
                    np.testing.assert_array_equal(
                        hand.layers[h.target][1], c * np.float32(r["tissue81"])
                    )
                    for a, b in zip(expected, fields(hand, cfg, t), strict=True):
                        np.testing.assert_array_equal(a, b)
                    raise ArithmeticError("fin del control")

                with patch.object(experiment, "PAINT", check):
                    with self.assertRaises(ArithmeticError):
                        experiment.render(h, r, None, None, experiment.banco.sim.fields)
                self.assertIs(h.layers[h.target][1], c)
                self.assertIs(h.gain, old)
                count += 1
            self.assertEqual(count, 6)

    def test_null(self):
        # Debe conservar el MP4 exactamente aunque se amplifique la respuesta tisular.
        r, h, _, _ = list(experiment.series("ajuste", 3650001))[4]
        self.assertEqual(r["law61"], "nulo")
        h.baseMaps = {}

        def paint(dir, A, E):
            cfg = dict(r, tissue81=A, exposure81=E)
            camera = experiment.banco.sim.Shade(cfg, h)
            camera.refine = True
            return experiment.render(h, cfg, dir, camera, experiment.banco.sim.fields)[
                "sha256"
            ]

        with TemporaryDirectory(dir=experiment.ROOT) as tmp:
            p = Path(tmp)
            base = paint(p, 1.0, 1.0)
            self.assertEqual(base, paint(p, 4.5, 1.0))
            self.assertNotEqual(base, paint(p, 1.0, 2.1))

    def test_final(self):
        base = experiment.ROOT
        seen = set()
        keys = set()
        hashes = set()
        stats = []
        for name, n in [
            ("ajuste", 360),
            ("escuelaA", 360),
            ("escuelaB", 360),
            ("prueba", 360),
            ("testigo", 360),
            ("inversion", 144),
            ("factorial", 96),
        ]:
            f = (
                base / "factorial" / "banco.json"
                if name == "factorial"
                else base / (name + ".json")
            )
            if not f.exists():
                self.skipTest("Se requieren los siete bancos completados")
            a = json.loads(f.read_text())
            seeds = {r["seed"] for r in a}
            self.assertFalse(seeds & seen)
            seen |= seeds
            rows = [v for r in a for v in r["rows"]] if name == "factorial" else a
            self.assertEqual(len(rows), n)
            for r in rows:
                self.assertNotIn(r["sha"], hashes)
                self.assertNotIn(r["key"], keys)
                hashes.add(r["sha"])
                keys.add(r["key"])
                self.assertEqual(
                    r["sha"],
                    sha256(
                        (base / name / "clips" / (r["key"] + ".mp4")).read_bytes()
                    ).hexdigest(),
                )
            stats.append(
                dict(
                    group=name,
                    films=len(rows),
                    hands=len(seeds),
                    manifest=sha256(f.read_bytes()).hexdigest(),
                )
            )
        self.assertEqual((len(seen), len(hashes)), (340, 2040))
        earlier, keys_before, hashes_before = prior()
        self.assertTrue(earlier.isdisjoint(seen))
        self.assertTrue(keys_before.isdisjoint(keys))
        self.assertTrue(hashes_before.isdisjoint(hashes))
        (Path(__file__).resolve().parent / "Manifiestos.json").write_text(
            json.dumps(stats, indent=1) + "\n"
        )


if __name__ == "__main__":
    unittest.main()
