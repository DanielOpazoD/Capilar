"""Pruebas de los modelos de memoria y sus artefactos sellados."""

import unittest
from hashlib import sha256
import json
import torch
import numpy as np
from datos512 import feature
from train525 import Model, objective
from inferir525 import predict, load
from rutas526 import HERE


def audit():
    def sha(f):
        return sha256(f.read_bytes()).hexdigest()

    root = HERE / "nube"
    card = json.loads((root / "matrices.json").read_text())
    cloud = json.loads((root / "Nube.json").read_text())
    assert cloud["verified"] and cloud["sources"] == dict(
        input=card["input"],
        program=sha(root / "entrenar525.py"),
        model=sha(HERE / "train525.py"),
    )
    hands = set(sum(card["seeds"].values(), []))
    assert (
        len(hands) == 696
        and max(hands) < 31049000
        and len(card["seeds"]["entrena"]) == 569
    )
    assert sum(len(a) for a in card["seeds"].values()) == 696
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
        cls.x = np.random.default_rng(525).normal(0, 0.1, (4, 19, 372)).astype("f")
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

    def test_freeze(self):
        # Perturbar los valores y máscaras tras cerrar cada reloj.
        arr = feature(self.x)
        with torch.no_grad():
            for arm in range(4):
                stop = 16
                future = self.x.copy()
                future[:, stop:] *= -1
                m = load(4 * arm)
                v, t = m(torch.from_numpy(arr))
                z, u = m(torch.from_numpy(feature(future)))
                torch.testing.assert_close(t, u, atol=1e-5, rtol=0)
                torch.testing.assert_close(v[:, :, 2], z[:, :, 2], atol=1e-5, rtol=0)
                self.assertFalse(torch.allclose(v[:, -1, 0], z[:, -1, 0]))

    def test_missing(self):
        from visibilidad512 import assess

        x = self.x.copy()
        x[:, 12:, 251] = 0
        c = assess(x[0])
        self.assertTrue(c["supported"])
        self.assertFalse(c["complete"])
        before = feature(x)
        x[:, 12:, 248:251] = 100
        np.testing.assert_array_equal(before, feature(x))
        x[:, 16:, 251:364:4] = 0
        self.assertFalse(assess(x[0])["supported"])

    def test_shared_delta(self):
        x = np.repeat(self.x[:, :1], 19, axis=1)
        x[:, 14:, 251:300:8] = 0
        x[:, 12:, 351] = 0
        self.assertEqual(float(np.abs(feature(x)[:, :, 392:412]).max()), 0)

    def test_focus(self):
        x = self.x.copy()
        x[:, :, 251] = 0
        x[:, 0, 351:364:4] = 0
        with torch.no_grad():
            for arm in range(4):
                m = Model(arm)
                _, _, _, w, _, _ = m(torch.from_numpy(feature(x)), True)
                self.assertEqual(w[:, :, 0].abs().max(), 0)
                self.assertEqual(w[:, 0].abs().max(), 0)
                torch.testing.assert_close(w[:, 1:].sum(2), torch.ones(4, 18))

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
            loss = objective(
                m,
                torch.from_numpy(feature(self.x)),
                y,
                True,
                torch.from_numpy(feature(self.x)),
            )
            loss.backward()
            self.assertTrue(all(p.grad.isfinite().all() for p in m.parameters()))


if __name__ == "__main__":
    unittest.main()
