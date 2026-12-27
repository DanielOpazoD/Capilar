"""Especialistas, controles ópticamente idénticos y separación de particiones."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch
from datos602 import generate

from entrenar662 import bank_data
from inferir661 import FIELDS, ROOT, model, predict
from nube.empaquetar661 import pack
from red661 import WIDTH, fingerprint


class Network(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        _, data = generate(("general", 927622))
        cls.args = tuple(data[k] for k in ("z", "q", "pos"))

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                pack(Path(d)), json.loads((ROOT / "Manifest661.json").read_bytes())
            )
        for i in range(4):
            self.assertEqual(model(i, "cpu").optical, i % 2 == 0)
            self.assertFalse(model(i, "cpu").training)
            c = json.loads((ROOT / f"pesos/color{i}.json").read_bytes())
            self.assertEqual(c["steps"], 14000)
            self.assertEqual(c["families"], 8192)

    def test_split(self):
        for key in ("g659tono", "e664base", "h665deriva"):
            with self.assertRaises(ValueError):
                bank_data(key)

    def test_shapes(self):
        x = fingerprint(*map(torch.from_numpy, self.args))
        self.assertTrue(torch.isfinite(x).all())
        self.assertEqual(x.shape, (8, 101, WIDTH))
        with self.assertRaises(ValueError):
            predict(self.args[0][1:], *self.args[1:])
        with self.assertRaises(ValueError):
            predict(*(a[:, :120] for a in self.args))

    def test_single(self):
        b, curves = predict(*self.args)
        self.assertEqual(curves.shape, (8, 101, 3))
        self.assertTrue((curves[:, :, 1] <= curves[:, :, 0]).all())
        self.assertTrue(((curves >= 0) & (curves <= 1)).all())
        self.assertEqual(set(b), set(FIELDS) | {"ok"})
        for i in (0, 2, 6):
            a, individual = predict(*(x[i : i + 1] for x in self.args))
            np.testing.assert_allclose(individual, curves[i : i + 1], atol=2e-5)
            for name, v in a.items():
                np.testing.assert_allclose(
                    v, b[name][i : i + 1], atol=3e-5, err_msg=name
                )

    def test_copy(self):
        _, data = generate(("copias", 927622))
        args = tuple(data[k][[0, 3]] for k in ("z", "q", "pos"))
        for v in args:
            np.testing.assert_array_equal(v[0], v[1])
        result, curves = predict(*args)
        np.testing.assert_allclose(curves[0], curves[1], atol=2e-5)
        for a in result.values():
            np.testing.assert_allclose(a[0], a[1], atol=2e-5)

    def test_bad_input(self):
        z, q, pos = [a.copy() for a in self.args]
        z[1, 2, 3, 0] = np.nan
        q[3, 4, 5] = np.inf
        pos[4:] = np.nan
        a, _ = predict(z, q, pos)
        self.assertEqual(
            a["ok"].tolist(), [True, False, True, False, True, True, True, True]
        )


if __name__ == "__main__":
    unittest.main()
