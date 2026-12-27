import json
import unittest

import numpy as np

from auditoria442 import audit
from metricas442 import HERE, read
from movimiento442 import evidence


class Measurements(unittest.TestCase):
    def test_flat(self):
        y = np.zeros((35, 48, 48))
        self.assertEqual(set(evidence(y).values()), {0.0})
        y[:10] += 10
        self.assertEqual(evidence(y)["wide"], 0.0)
        self.assertEqual(evidence(y)["darkening"], 10.0)

    def test_slide(self):
        y = np.zeros((35, 48, 48))
        for i in range(35):
            y[i, :, i : i + 8] = 25.0
        d = evidence(y)
        self.assertGreater(d["wide"], d["cancel"])
        self.assertAlmostEqual(d["ratio"], 1.0)

    def test_repeat_audit(self):
        self.assertEqual(
            audit(read()), json.loads((HERE / "Auditoria442.json").read_text())
        )

    def test_pairs(self):
        d = json.loads((HERE / "Pixeles442b.json").read_text())
        used = [p[k] for p in d["interventions"]["pairs"] for k in ("a", "b")]
        self.assertEqual(len(set(used)), len(used))
        self.assertEqual(len(used), 960)
        lut = {r["key"]: r for r in read()}
        for p in d["pairs"]:
            if p["sameThroughWindow"]:
                a = lut[p["key"]]
                b = lut[p["control"]]
                self.assertEqual(a["final_side"], b["final_side"])
                self.assertAlmostEqual(
                    float(a["final_t"] or 0), float(b["final_t"] or 0), places=4
                )

    def test_curves(self):
        values = json.loads((HERE / "Curvas442.json").read_text())
        for d in values.values():
            for k, n in [
                ("observed", 38),
                ("recovery", 14),
                ("stall", 14),
                ("visible", 30),
            ]:
                self.assertEqual(len(d[k]), n)
                self.assertTrue(np.isfinite(d[k]).all())
