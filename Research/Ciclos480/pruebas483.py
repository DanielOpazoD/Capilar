"""Validez de las transformaciones, entrenamiento y lectura de nuevos pesos."""

import unittest, json
from hashlib import sha256
import numpy as np
from datos483 import HERE, fuse


class Entrenamiento(unittest.TestCase):
    def test_datos(self):
        x = np.arange(38 * 124).reshape(38, 124).astype("f")
        p = np.zeros((19, 124), dtype="f")
        y = fuse(x, p)
        self.assertEqual(y.shape, (19, 372))
        np.testing.assert_array_equal(y[:, :248].reshape(x.shape), x)
        np.testing.assert_array_equal(y[:, 248:], p)
        x[0, 0] = np.nan
        with self.assertRaises(ValueError):
            fuse(x, p)

    def test_coste_y_cierre(self):
        c = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(c["verified"])
        self.assertEqual(c["networks"], 16)
        self.assertEqual(c["steps"], 24000)
        self.assertEqual(c["presentations"], 3840000)
        self.assertEqual(sum(i["jobs"] for i in c["stages"]), 4)
        self.assertLess(c["usdWithWait"], 2)
        final = json.loads((HERE / "nube/Restauracion.json").read_text())
        self.assertTrue(
            all(final[x] == 0 for x in ["serviceDelta", "roleDelta", "pilotBuckets"])
        )
        self.assertEqual(final["removed"], dict(jobs=2, buckets=1, accounts=1))

    def test_procedencia(self):
        info = json.loads((HERE / "nube/Nube.json").read_text())
        sources = info["sources"]
        for name, file in [
            ("model", "train483.py"),
            ("program", "nube/entrenar483.py"),
        ]:
            self.assertEqual(
                sha256((HERE / file).read_bytes()).hexdigest(), sources[name]
            )
        self.assertEqual(
            sources["input"],
            json.loads((HERE / "nube/matrices.json").read_text())["input"],
        )
        for i in range(16):
            path = HERE / f"nube/pesos/color{i}.npz"
            card = json.loads(path.with_suffix(".json").read_text())
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), card["sha256"])
            self.assertEqual(
                (card["index"], card["fold"], card["arm"]), (i, i % 4, i // 4)
            )
            self.assertIn("L4", card["gpu"])
            self.assertEqual(card["batch"] * card["steps"], 240000)
            self.assertEqual(card["minimum"], min(t[2] for t in card["trace"]))
            self.assertEqual({key: card[key] for key in sources}, sources)
            with np.load(path, allow_pickle=False) as f:
                self.assertTrue(all(np.isfinite(f[k]).all() for k in f.files))


class Red(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch

        torch.set_num_threads(1)

    def test_desplazamiento(self):
        import torch
        from train483 import shift

        x = torch.rand(4, 19, 372)
        t = torch.arange(38)[None, :].float().expand(4, -1) * 0.25 + 0.5
        y = torch.cat([torch.zeros(4, 4), t], 1)
        y[:, 0] = torch.tensor([0, 7.5, 8.0, 9.75])
        a, b = shift(x, y, torch.zeros(4, 1))
        torch.testing.assert_close(x, a)
        torch.testing.assert_close(y, b)
        a, b = shift(x, y, torch.tensor([[-0.5], [0.5], [-0.5], [0.5]]))
        torch.testing.assert_close(b[:, 0], torch.tensor([0.0, 7.96875, 7.5, 9.75]))
        self.assertTrue((b[:, 5:] - b[:, 4:-1] >= 0).all())
        torch.testing.assert_close(b[:, -2:], t[:, -2:])
        torch.testing.assert_close(a[:, -1], x[:, -1])

    def test_inferencia(self):
        import inferir483

        x = np.random.default_rng(483).normal(size=(2, 19, 372)).astype("f")
        with self.assertRaises(ValueError):
            inferir483.predict(x[:, :18])
        with self.assertRaises(ValueError):
            inferir483.predict(np.full_like(x, np.nan))
        first = inferir483.predict(x)
        second = inferir483.predict(x[::-1].copy())[::-1]
        for a, b in zip(first, second, strict=True):
            self.assertEqual(len(a["ordinal"]), 17)
            self.assertEqual(len(a["recovery"]), 38)
            for k in ["event", "late", "stop", "end", "at8"]:
                self.assertTrue(0 <= a[k] <= 1)
                self.assertAlmostEqual(a[k], b[k], places=5)

    def test_sin_espacio(self):
        import torch
        from inferir483 import load

        x = torch.zeros(1, 19, 372)
        y = x.clone()
        y[:, :, 248:] = 1
        with torch.inference_mode():
            torch.testing.assert_close(load(0)(x), load(0)(y))
            self.assertFalse(torch.allclose(load(4)(x)[0], load(4)(y)[0]))


if __name__ == "__main__":
    unittest.main()
