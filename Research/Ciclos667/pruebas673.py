import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from evaluar671 import HERE, weights
from nube.empaquetar669 import pack
from reloj673 import apply, interval, train, veto


class Auditar(unittest.TestCase):
    def test_training_manifest(self):
        with tempfile.TemporaryDirectory() as root:
            digest = pack(Path(root))
        self.assertEqual(
            digest, json.loads((HERE / "nube/Manifest669.json").read_text())
        )
        source = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(source["verified"])
        self.assertEqual(source["steps"], 48000)
        for i in range(4):
            path = HERE / f"nube/pesos/color{i}.json"
            d = json.loads(path.read_text())
            self.assertEqual(
                hashlib.sha256(path.with_suffix(".npz").read_bytes()).hexdigest(),
                d["sha256"],
            )
            self.assertEqual(d["index"], i)
            for key in ("program", "model", "input"):
                self.assertEqual(source["sources"][key], d[key])
        self.assertEqual(len(weights(HERE / "nube/pesos")), 4)

    def test_veto_never_adds(self):
        old = np.array([np.nan, 3.0, 5.0, 7.0])
        pred = np.zeros((4, 3, 2))
        pred[:, 2, 1] = [0.9, 0.1, 0.2, np.nan]
        np.testing.assert_allclose(
            veto(old, pred, 0.2), [np.nan, np.nan, 5.0, 7.0], equal_nan=True
        )

    def test_boundaries(self):
        old = np.array([np.nan, 0.01, 7.99, 4.0])
        pred = np.ones((4, 3, 2))
        pred[3, 0, 1] = np.nan
        card = {"model": "reloj", "bias": 1.0, "coeff": [0.0, 0.0, 0.0, 0.0]}
        np.testing.assert_allclose(
            apply(old, pred, card), [np.nan, 0.26, 8.0, 4.0], equal_nan=True
        )

    def test_paired(self):
        rng = np.random.default_rng(673)
        truth = rng.uniform(2, 7, 50)
        old = truth - 0.1 + rng.normal(0, 0.01, 50)
        pred = rng.random((50, 3, 2))
        plan = train((None, np.repeat(np.arange(25), 2), None, truth, old, pred, None))
        model = plan["modelos"][plan["seleccion"]]
        new = apply(old, pred, model)
        _, _, high = interval(truth, np.repeat(np.arange(25), 2), old, new)
        self.assertLess(high, -0.05)
