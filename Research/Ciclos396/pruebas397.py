"""Pruebas portables de los canales ópticos y del recuento histórico."""

import json
import unittest
from hashlib import sha256

import numpy as np

from calidad397 import CHANNELS, extract
from estudio397 import HERE, backup, report


def example(n=3):
    t = np.linspace(1, 0.1, 38)
    a = np.linspace(9.0, 11.0, 13)
    g = np.tile((t[:, None] * a)[None, :, :], (n, 1, 1))
    return {"valid": np.ones(n, bool), "noise": np.full(n, 0.6), "g": g, "b": g * 1.3}


class Shapes(unittest.TestCase):
    def test_shape(self):
        x = extract(example())
        self.assertEqual(x.shape, (3, 38, len(CHANNELS)))
        self.assertEqual(x.dtype, np.float32)
        self.assertTrue(np.isfinite(x).all())

    def test_invalid_mask(self):
        a = example()
        a["valid"][1] = False
        self.assertTrue((extract(a)[1] == 0).all())
        self.assertEqual(extract(example(0)).shape, (0, 38, 8))

    def test_bad(self):
        for update in (
            {"g": np.full((3, 38, 13), np.nan)},
            {"b": np.zeros((3, 37, 13))},
            {"noise": np.array([-1.0, 0.0, 1.0])},
            {"valid": np.ones((3, 1))},
        ):
            with self.assertRaises(ValueError):
                extract({**example(), **update})

    def test_single(self):
        x = example()
        x["g"][1, 5, 1] += 22
        observed = extract(x)
        for i in range(3):
            v = extract({k: z[i : i + 1] for k, z in x.items()})
            np.testing.assert_array_equal(v[0], observed[i])

    def test_orthogonal(self):
        x = example(1)
        y = extract(x)[0]
        x["g"][:, 18:] += 3.9
        x["b"][:, 18:] -= 3.0
        z = extract(x)[0]
        self.assertLess(backup(z)[0], backup(y)[0])
        self.assertGreater(z[-1, 4], y[-1, 4])
        np.testing.assert_allclose(y[:, 6], z[:, 6], atol=1e-6)

    def test_single_bad_patch(self):
        x = example(1)
        y = extract(x)
        x["g"][:, 18:, 0] += 15
        z = extract(x)
        self.assertLess(z[0, -1, 0], y[0, -1, 0])
        self.assertGreater(z[0, -1, 1], 0.8)

    def test_dark(self):
        x = example(1)
        x["g"].fill(0)
        x["b"].fill(0)
        self.assertTrue((extract(x) == 0).all())

    def test_stop_evidence(self):
        x = example(1)
        for k in ("g", "b"):
            x[k][:, 12:, :] = x[k][:, 12:13, :]
        support, zones = backup(extract(x)[0])
        self.assertGreater(support, 0.8)
        self.assertGreater(zones, 0.9)
        self.assertAlmostEqual(float(extract(x)[0, -1, 5]), 0.0)

    def test_metrics(self):
        d = json.loads((HERE / "Calidad397.json").read_text())
        self.assertEqual(
            sha256((HERE / "calidad397.py").read_bytes()).hexdigest(), d["source"]
        )
        self.assertEqual(report(d["cases"]), d["metrics"])
        for r in d["cases"]:
            self.assertEqual(
                r["optical"], r["support"] >= 0.45 and r["zones"] >= 7 / 13
            )
            self.assertEqual(r["progress"], r["optical"] and r["drop"] > 0.02)
        self.assertEqual(len({r["id"] for r in d["cases"]}), len(d["cases"]))


if __name__ == "__main__":
    unittest.main()
