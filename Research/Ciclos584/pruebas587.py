"""Controles instrumentales y de separación de los bancos."""

import json
import unittest

import numpy as np

from banco584 import WORK, paired
from cuadros588 import CODE, decode
from fotometria587 import gauges
from reglas587 import gates

BANKS = ["desarrollo", "calibra", "nuevo", "adverso", "cuadros", "reto", "solape"]


class Revision(unittest.TestCase):
    def test_sensor(self):
        a, _, _, b = paired((5845000, "desarrollo"))
        x = np.repeat(a[:1], 4, 0)
        z = np.repeat(b[:1], 4, 0)
        x[:, :, 9:] = 1
        x[1, 99, 11] = 0
        x[2, 3, 10] = 0
        z[3, 20, 1] = np.nan
        q = gauges(x, z)
        self.assertEqual(q["valid"].tolist(), [True, False, False, False])
        self.assertTrue(q["rgb_ok"].all())
        self.assertFalse(gates(q)[0][1:].any())
        with self.assertRaises(ValueError):
            gauges(x, z[:, :80])

    def test_modulacion(self):
        # Las dos fuentes no comparten código ni amplitud. Añadir deriva lineal.
        t = np.arange(8)[None, :, None, None]
        v = np.full((121, 21, 2, 2), 28.0)
        v[20:, :13, :, 1] *= np.exp([0.045, 0.027])
        frames = 80 + t * 0.12 + np.einsum("lt,nslc->ntsc", CODE, v)
        z = np.zeros((101, 60))
        z[:, 39] = 1
        light, b = decode(frames, z)
        np.testing.assert_allclose(light[:, 1], 0.045, atol=1e-6)
        np.testing.assert_allclose(light[:, 2], 0.027, atol=1e-6)
        np.testing.assert_allclose(b[:, 0], 0.0225, atol=1e-6)
        self.assertTrue((light[:, 9:] == 1).all())

    def test_contaminacion(self):
        a, _, _, b = paired((5845008, "desarrollo"))
        q = gauges(a, b)
        r = gauges(a[:1], b[:1])
        for k, v in q.items():
            np.testing.assert_allclose(v[:1], r[k], atol=1e-7, equal_nan=True)

    @unittest.skipUnless((WORK / "solape_y.json").exists(), "Requiere bancos")
    def test_separacion(self):
        seen = set(range(5840000, 5843072)) | set(range(5844000, 5844320))
        for bank in BANKS:
            rows = json.loads((WORK / f"{bank}_y.json").read_text())
            groups = {r["grupo"] for r in rows}
            self.assertFalse(groups & seen)
            seen |= groups
            self.assertEqual(len({r["id"] for r in rows}), len(rows))
            with np.load(WORK / f"{bank}_x.npz") as f:
                self.assertEqual(f["luz"].shape, (len(rows), 101, 12))
                self.assertEqual(f["brillo"].shape, (len(rows), 101, 4))


if __name__ == "__main__":
    unittest.main()
