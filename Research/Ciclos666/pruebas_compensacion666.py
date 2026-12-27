"""Controles causales, semillas y aritmética de la prueba de estrés."""

import csv
import unittest
from pathlib import Path

import numpy as np

import compensacion666 as c


class Compensacion(unittest.TestCase):
    def test_family_plan(self):
        plan = c.plan()
        self.assertEqual(len(plan), 512)
        self.assertEqual({s for _, s in plan}, set(range(14_600_000, 14_600_512)))
        for engine in c.MOTORS:
            groups = [s % 8 for m, s in plan if m == engine]
            np.testing.assert_array_equal(np.bincount(groups), np.repeat(32, 8))

    def test_byte_check(self):
        x = np.array([0.0], dtype="f")
        y = np.array([-0.0], dtype="f")
        with self.assertRaises(ValueError):
            c.identical((x,), (y,))
        with self.assertRaises(ValueError):
            c.identical((x,), (x.astype(float),))
        with self.assertRaises(ValueError):
            c.identical((x,), ())

    def test_counterfactual(self):
        for index in (0, 49, 176, 256, 267, 297):
            engine, seed = c.plan()[index]
            src = c.MOTORS[engine]
            sensor, camera, generator = (
                getattr(src, "sensor", None),
                getattr(src, "camera", None),
                src.family,
            )
            phases = []

            def verify(scale, paired, mixed, phases=phases):
                phases.append(scale)
                if scale == 0:
                    c.identical(paired, mixed)

            time, clean, variants = c.scenarios(engine, seed, verify)
            self.assertEqual(tuple(phases), c.LAMBDAS)
            self.assertGreaterEqual(time, c.BINS[seed % 8])
            self.assertLess(time, c.BINS[seed % 8 + 1])
            c.identical(clean, variants[0.0][0])
            self.assertFalse(np.array_equal(variants[0.0][0][0], variants[1.0][0][0]))
            self.assertFalse(np.array_equal(variants[0.0][1][0], variants[1.0][1][0]))
            for mixed, matched in variants.values():
                for obs in (mixed, matched):
                    c.identical(
                        (obs[0][:20], obs[0][:, 13:], obs[1][:, 13:], obs[2]),
                        (clean[0][:20], clean[0][:, 13:], clean[1][:, 13:], clean[2]),
                    )
            self.assertIs(src.family, generator)
            self.assertIs(getattr(src, "sensor", None), sensor)
            self.assertIs(getattr(src, "camera", None), camera)

    def test_overshoot(self):
        values = np.array([c.overshoot(*job) for job in c.plan()])
        self.assertEqual(np.count_nonzero(values < 0), 510)
        self.assertAlmostEqual(float(np.median(values)), -0.11340547, places=6)

    def test_summary(self):
        records = []
        for engine, seed in c.plan():
            t = c.BINS[seed % 8]
            for scale in c.LAMBDAS:
                records.append(
                    (engine, seed, scale, t, t, t if not scale else np.nan, t + 0.5)
                )
        table = list(c.summarize(records))
        self.assertEqual(len(table), 48)
        for r in table:
            n = r["familias"]
            self.assertEqual(r["aciertos"], n)
            self.assertEqual(r["aciertosMismaLuz"], 0)
            self.assertEqual(r["fpMixta"], n if not r["lambda"] else 0)
            self.assertEqual(r["aciertaYDescartaMixta"], 0 if not r["lambda"] else n)
        with self.assertRaises(ValueError):
            list(c.summarize(records + records[:1]))

    def test_locked_report(self):
        with Path(__file__).with_name("Estres666.csv").open() as stream:
            records = list(csv.DictReader(stream))
        self.assertEqual(len(records), 48)
        for group, n in [("total", 512), ("1-6", 192), ("6-8", 320), ("7.5-8", 128)]:
            for scale in c.LAMBDAS:
                family = {
                    r["motor"]: r
                    for r in records
                    if r["T90_del_par_s"] == group and float(r["lambda"]) == scale
                }
                self.assertEqual(int(family["total"]["familias"]), n)
                for field in list(family["total"])[3:]:
                    self.assertEqual(
                        int(family["total"][field]),
                        sum(int(family[k][field]) for k in c.MOTORS),
                    )
                if scale == 0:
                    self.assertEqual(
                        family["total"]["llegadasConCifra"], family["total"]["fpMixta"]
                    )
                    self.assertEqual(family["total"]["aciertaYDescartaMixta"], "0")


if __name__ == "__main__":
    unittest.main()
