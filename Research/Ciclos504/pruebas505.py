"""Pruebas de los modelos de memoria y sus artefactos sellados."""

import unittest
from hashlib import sha256
import json
import torch
import numpy as np
from datos505 import feature
from train505 import Model, objective
from inferir505 import predict, load
from rutas508 import HERE


def audit():
    def sha(f):
        return sha256(f.read_bytes()).hexdigest()

    root = HERE / "nube"
    card = json.loads((root / "matrices.json").read_text())
    cloud = json.loads((root / "Nube.json").read_text())
    assert cloud["verified"] and cloud["sources"] == dict(
        input=card["input"],
        program=sha(root / "entrenar505.py"),
        model=sha(HERE / "train505.py"),
    )
    hands = set(sum(card["seeds"].values(), []))
    assert (
        len(hands) == 472
        and max(hands) < 31041000
        and len(card["seeds"]["entrena"]) == 387
    )
    assert sum(len(a) for a in card["seeds"].values()) == 472
    units = set()
    seen = 0
    for i in range(16):
        f = root / f"pesos/color{i}.json"
        meta = json.loads(f.read_text())
        assert meta["gpu"] == "NVIDIA L4" and meta["index"] == i
        assert all(meta[k] == v for k, v in cloud["sources"].items()) and meta[
            "sha256"
        ] == sha(f.with_suffix(".npz"))
        units.add((meta["group"], meta["worker"]))
        seen += meta["steps"] * meta["batch"]
    assert seen == cloud["presentations"] and len(units) == 4
    return card


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.x = np.random.default_rng(505).normal(0, 0.1, (4, 19, 372)).astype("f")
        cls.x[:, :, 251:364:4] = 1

    def test_sources(self):
        audit()

    def test_causality(self):
        arr = feature(self.x)
        for j in range(3):
            future = self.x.copy()
            future[:, 16 + j :] += 2
            masked = feature(future)
            self.assertTrue(np.array_equal(arr[:, : 16 + j], masked[:, : 16 + j]))
            with torch.no_grad():
                for arm in range(4):
                    m = load(arm * 4)
                    paired = zip(
                        m(torch.from_numpy(arr)),
                        m(torch.from_numpy(masked)),
                        strict=True,
                    )
                    for a, b in paired:
                        torch.testing.assert_close(
                            a[:, : j + 1], b[:, : j + 1], rtol=0, atol=1e-5
                        )

    def test_reverse(self):
        a = predict(self.x)
        b = predict(self.x[::-1].copy())
        for r, s in zip(a, reversed(b), strict=True):
            for k in r["curve"]:
                np.testing.assert_allclose(r["curve"][k], s["curve"][k], atol=1e-5)

    def test_bad(self):
        for v in [self.x[:, :18], self.x[0], self.x[:, :, :371], self.x * np.nan]:
            with self.assertRaises(ValueError):
                feature(v)

    def test_gradient(self):
        for arm in range(4):
            m = Model(arm)
            y = torch.zeros(4, 42)
            y[:2, 0] = torch.tensor([7.9, 8.1])
            y[:2, 35:] = 0.91
            y[2:, 35:] = 0.895
            loss = objective(m, torch.from_numpy(feature(self.x)), y, True)
            loss.backward()
            self.assertTrue(all(p.grad.isfinite().all() for p in m.parameters()))


if __name__ == "__main__":
    unittest.main()
