import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from muestras609 import simulate

from geometria614 import describe
from inferir616 import HERE, predict
from nube.empaquetar615 import pack
from red615 import Clock


class ClockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.batch = simulate(6719674)[:3]
        cls.signal = describe(*map(torch.from_numpy, cls.batch))

    def test_backward(self):
        for spatial in (True, False):
            model = Clock(spatial)
            with torch.autocast("cpu", dtype=torch.bfloat16):
                logits, density, t, path, c = model(self.signal)
                self.assertEqual(tuple(logits.shape), (8, 4))
                self.assertEqual(tuple(density.shape), (8, 101))
                loss = sum(a.square().mean() for a in (logits, density, t, path, c))
            loss.backward()
            self.assertTrue(
                all(torch.isfinite(p.grad).all() for p in model.parameters())
            )

    def test_ablation(self):
        net = Clock(False).eval()
        x = self.signal
        y = x.clone()
        y[:, :, 4:24] += 1
        y[:, :, 72:77] = 0
        for a, b in zip(net(x), net(y)):
            torch.testing.assert_close(a, b)

    def test_order(self):
        m = Clock().eval()
        for a, b in zip(m(self.signal), m(self.signal.flip(0))):
            torch.testing.assert_close(a, b.flip(0), atol=1.0e-4, rtol=1.0e-4)
        with self.assertRaises(ValueError):
            m(self.signal[:, :98])

    def test_device(self):
        for device in ["cpu"] + (["mps"] if torch.backends.mps.is_available() else []):
            net = Clock().to(device).eval()
            with patch("inferir616.network", return_value=net):
                result = predict(*self.batch, device=device, ablation=True)
            self.assertTrue(
                all(v.shape == (8,) and np.isfinite(v).all() for v in result.values())
            )
            np.testing.assert_allclose(result["flat"], result["spatial"])

    def test_sources(self):
        with tempfile.TemporaryDirectory() as d:
            actual = pack(Path(d))
        self.assertEqual(
            actual, json.loads((HERE / "nube/Manifest615.json").read_text())
        )
        if (HERE / "nube/Nube.json").exists():
            card = json.loads((HERE / "nube/Nube.json").read_text())
            self.assertEqual(set(card["sources"].values()), set(actual.values()))
            self.assertTrue(card["verified"])
            for index in range(4):
                p = HERE / f"nube/pesos/color{index}.npz"
                c = json.loads(p.with_suffix(".json").read_text())
                self.assertEqual(
                    c["sha256"], hashlib.sha256(p.read_bytes()).hexdigest()
                )
                self.assertEqual(c["steps"], 10200)


if __name__ == "__main__":
    unittest.main()
