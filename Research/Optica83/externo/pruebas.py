"""Controles de diseño sin cargar pesos, políticas de aceptación ni resultados."""

import json
import unittest

import numpy as np

from evaluar import audit, records
from generar import COUNT, END, HOME, ROOT, SHIFT, deficit, scene, sha


class Test(unittest.TestCase):
    def test_generation(self):
        with np.load(HOME / "externo.npz") as f:
            self.assertEqual(f.files, ["x"])
            x = f["x"]
        self.assertEqual(x.shape, (6 * COUNT, 39, 15, 4))
        for name, digest in json.loads((ROOT / "Huellas.json").read_text()).items():
            self.assertEqual(sha(HOME / name), digest)
        for i in range(COUNT):
            z, meta = scene(i)
            self.assertTrue(np.array_equal(x[i * 6 : i * 6 + 6], z))
            self.assertEqual(meta[0]["T"] + SHIFT, meta[2]["T"])
            n = meta[0]["preBins"] + 1
            for a, b in ((0, 4), (1, 5)):
                self.assertTrue(np.array_equal(z[a, :n], z[b, :n]))
                self.assertFalse(np.array_equal(z[a, n:], z[b, n:]))
            self.assertTrue(np.array_equal(z[0][:, 13:], z[2][:, 13:]))
            self.assertFalse(np.array_equal(z[0][:, 13:], z[1][:, 13:]))

    def test_target(self):
        for t in [1.4, 4.0, 6.0, 9.35]:
            d = deficit(np.array([t - 0.01, t, t + 0.01]), t, 0.66, 1.75)
            self.assertGreater(d[0], 0.1)
            self.assertLess(d[2], 0.1)
            self.assertAlmostEqual(d[1], 0.1)

    def test_all_abstain(self):
        _, meta = scene(0)
        t = np.full(6, -1.0)
        v = audit(records(meta, t, t), np.zeros((6, 12, 38, 9)))
        self.assertEqual(v["total"]["abstained"], 6)
        self.assertEqual(v["total"]["sensitivity"], 0)
        self.assertIsNone(v["light"]["withinAmongValid"])
        self.assertEqual(v["light"]["bothAbstain"], 1)
        self.assertEqual(v["shift"]["withinAmongAll"], 0.0)
        json.dumps(v, allow_nan=False)

    def test_counterfactuals(self):
        _, meta = scene(0)
        t = meta[0]["T"]
        times = np.array([t, t + 0.25, t + SHIFT, t, -1.0, -1.0])
        at = np.where(times > 0, 9.875, -1.0)
        out = np.zeros((6, 12, 38, 9))
        v = audit(records(meta, times, at), out)
        self.assertEqual(v["light"]["within025"], 1)
        self.assertEqual(v["shift"]["within025"], 1)
        self.assertEqual(v["continuation"]["isolatedHit"], 2)
        self.assertEqual(v["byMode"]["nulo"]["fp"], 1)
        self.assertEqual(v["total"]["fp"], 1)
        at[0] = END[0]
        w = audit(records(meta, times, at), out)
        self.assertEqual(w["total"]["early"], 1)
        self.assertEqual(w["total"]["fp"], 2)
        self.assertEqual(w["continuation"]["differentAnnouncementInCommonPrefix"], 1)
        self.assertEqual(w["light"]["bothValid"], 0)
        json.dumps(w, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
