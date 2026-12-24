"""Validez de las transformaciones, entrenamiento y lectura de nuevos pesos."""

import unittest, json
from hashlib import sha256
import numpy as np
from datos483 import fuse
from rutas490 import HERE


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
        self.assertEqual(c["steps"], 25600)
        self.assertEqual(c["presentations"], 4096000)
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
            ("model", "train489.py"),
            ("program", "nube/entrenar489.py"),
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
            self.assertEqual(card["batch"] * card["steps"], 256000)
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
        from train489 import shift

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
        import inferir489

        x = np.random.default_rng(489).normal(size=(2, 19, 372)).astype("f")
        with self.assertRaises(ValueError):
            inferir489.predict(x[:, :18])
        with self.assertRaises(ValueError):
            inferir489.predict(np.full_like(x, np.nan))
        first = inferir489.predict(x)
        second = inferir489.predict(x[::-1].copy())[::-1]
        for a, b in zip(first, second, strict=True):
            self.assertEqual(len(a["cdf"]), 76)
            self.assertEqual(len(a["recovery"]), 38)
            for k in ["event", "late", "stop", "end", "at8"]:
                self.assertTrue(0 <= a[k] <= 1)
                self.assertAlmostEqual(a[k], b[k], places=5)

            self.assertTrue(np.all(np.diff(a["cdf"]) >= -1e-7))
            self.assertAlmostEqual(a["cdf"][-1], 1.0, places=5)
            self.assertAlmostEqual(1.0 - a["cdf"][59], a["mass"], places=5)
            self.assertTrue(0.5 <= a["before"] < 8)
            self.assertTrue(a["q10"] <= a["median"] <= a["q90"])

    def test_corte(self):
        import torch
        from train489 import moments, Model

        model = Model(1)
        logits = torch.full((2, 82), -20.0)
        logits[0, 6 + 59] = 20.0
        logits[1, 6 + 60] = 20.0
        _, mass, mean, _ = moments(logits, model.bins)
        self.assertAlmostEqual(mass[0].item(), 0.0, places=5)
        self.assertAlmostEqual(mass[1].item(), 1.0, places=5)
        self.assertLess(mean[0], 8.0)
        self.assertGreater(mean[1], 8.0)

    def test_control_no_entrena_duracion(self):
        import torch
        from train489 import Model, objective

        torch.manual_seed(489)
        m = Model(2)
        x = torch.ones(4, 19, 372)
        y = torch.zeros(4, 42)
        y[:, 1] = 1
        loss = objective(m, x, y)
        loss.backward()
        self.assertTrue(torch.isfinite(loss))
        grad = m.readout[-1].bias.grad
        self.assertTrue(torch.all(grad[6:] == 0))
        self.assertTrue(grad[2] == 0)
        self.assertGreater(grad[0], 0)

    def test_sin_fuga_de_banco(self):
        d = json.loads((HERE / "nube/matrices.json").read_text())
        train, val = map(set, d["seeds"].values())
        self.assertTrue(train.isdisjoint(val))
        self.assertEqual((len(train), len(val)), (387, 85))
        self.assertLess(max(train | val), 31041001)
        self.assertEqual((d["n"], d["v"]), (9 * len(train), 9 * len(val)))


if __name__ == "__main__":
    unittest.main()
