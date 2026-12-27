"""Pruebas portables sin pesos del resto del proyecto ni videos."""

import csv
import itertools
import json
import unittest

import numpy as np

from metricas394 import HERE, bootstrap, gate, mark, read, summarize
from trayectorias394 import T, reconstruct, templates


class Curvas(unittest.TestCase):
    def setUp(self):
        self.q = np.ones((1, 38)) / 38
        self.c = templates()[0]

    def test_anchored(self):
        np.testing.assert_allclose(np.diagonal(self.c, axis1=1, axis2=2), 0.1)
        self.assertTrue((np.diff(self.c, axis=-1) <= 0).all())

    def test_stall(self):
        for profile in self.c[:, 26]:
            v = reconstruct(profile[None, :], self.q)[0]
            w = reconstruct(np.maximum(profile, 0.12)[None, :], self.q)[0]
            self.assertGreater(v["cross"], w["cross"])
            self.assertLess(abs(v["physical"] - 7), 0.5)
            self.assertAlmostEqual(sum(v["mix"]), 1.0)
            self.assertAlmostEqual(sum(v["density"]), 1.0)

    def test_order(self):
        d = self.c[1, [12, 17, 24, 29]]
        ordered = reconstruct(d, np.repeat(self.q, len(d), axis=0))
        self.assertTrue(
            all(a["time"] < b["time"] for a, b in itertools.pairwise(ordered))
        )
        for i, item in enumerate(ordered):
            solo = reconstruct(d[i : i + 1], self.q)[0]
            np.testing.assert_allclose(solo["density"], item["density"])
            self.assertAlmostEqual(item["p8"], sum(item["density"][30:]))

    def test_bad(self):
        for bad in [self.q * 0, -self.q, self.q[:, :37], self.q * np.nan]:
            with self.assertRaises(ValueError):
                reconstruct(self.q, bad)

    def test_cutoff(self):
        def assess(t, side, at=12):
            return mark(
                {
                    "start": 2,
                    "T": t,
                    "k_side": str(side),
                    "k_at": str(at),
                    "k_t": "7.5" if side == -1 else "",
                },
                "k",
            )

        self.assertTrue(assess("", 1)["controlFP"])
        self.assertTrue(assess(7, -1, 8.99)["early"])
        self.assertFalse(assess(7, -1, 9)["joint"])
        self.assertTrue(assess(7.001, -1)["joint"])
        self.assertTrue(assess(8, 1)["long"])
        self.assertTrue(assess(8, -1)["under"])
        self.assertTrue(assess(7.99, 1)["over"])


@unittest.skipUnless((HERE / "Evaluacion394.csv").exists(), "Banco aún cerrado")
class Reports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read()
        cls.report = json.loads((HERE / "Resultados394.json").read_text())

    def test_preserve(self):
        self.assertEqual(sum(bool(r["T"]) for r in self.rows), 384)
        self.assertEqual(sum(6 <= float(r["T"] or 0) < 8 for r in self.rows), 256)
        self.assertEqual(sum(r["case"] == "detenida" for r in self.rows), 384)
        self.assertEqual(len({r["seed"] for r in self.rows}), 24)

    def test_identical(self):
        instances = {}
        for r in self.rows:
            instances.setdefault(r["sha"], []).append(r)
        a, b = next(rr for rr in instances.values() if len(rr) == 2)
        self.assertNotEqual(bool(a["T"]), bool(b["T"]))
        for k in ("conjunto_event", "conjunto_ended", "fit_cross", "fit_time"):
            self.assertAlmostEqual(float(a[k]), float(b[k]), places=4)

    def test_reproduce(self):
        self.assertEqual(self.report["both"], summarize(self.rows))
        self.assertEqual(self.report["bootstrap"], bootstrap(self.rows))
        self.assertEqual(self.report["gate"], gate(self.report))

    def test_risk(self):
        with (HERE / "Alertas394.csv").open() as f:
            alerts = list(csv.DictReader(f))
        for name in self.report["gate"]["risk"]:
            ids = {r["key"] for r in self.rows if r["tag"] == name}
            for k, v in self.report["gate"]["risk"][name].items():
                for flag, count in v.items():
                    self.assertEqual(
                        count,
                        sum(
                            r["key"] in ids
                            and r["method"] == "final"
                            and k in r["new_vs"].split(",")
                            and r["alert"] == flag
                            for r in alerts
                        ),
                    )

    def test_curves(self):
        traces = json.loads((HERE / "Curvas394.json").read_text())
        self.assertEqual({r["key"] for r in self.rows}, set(traces))
        for r in self.rows:
            if int(r["valid"]):
                q = traces[r["key"]]
                self.assertEqual(len(q["density"]), len(T))
                self.assertAlmostEqual(sum(q["density"]), 1.0)
                self.assertTrue(np.isfinite(q["fit"]).all())
                self.assertTrue(all(0 <= v <= 1 for v in q["trace"]))


if __name__ == "__main__":
    unittest.main()
