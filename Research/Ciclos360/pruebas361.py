"""Pruebas de inferencia en el repositorio completo con los perfiles de desarrollo."""

import json
import unittest

import numpy as np

from experto361 import MODEL, predict
from lector364 import display, verify
from observabilidad360 import PREV, B
from perfil361 import features
from politica363 import choose, combine, long_gate, policies, veto


class Inference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        verify()
        with np.load(PREV / "examen.npz", allow_pickle=False) as f:
            cls.z = {k: f[k][:12] for k in f if k != "proof"}
        cls.model = json.loads(MODEL.read_text())
        cls.visual = json.loads((B / "calidad_anterior.json").read_text())

    def test_batch_independence(self):
        a, c = features(self.z)
        b, t = features({k: v[2:3] for k, v in self.z.items()})
        np.testing.assert_allclose(c[2], t[0], atol=1e-5)
        for key in ("finish", "long", "corrected"):
            self.assertAlmostEqual(
                predict(a[2], None, self.model)[key],
                predict(b[0], None, self.model)[key],
                places=4,
            )
        self.assertEqual(policies(None, a[2], None, self.model)[0]["principal"], None)

    def test_no_input(self):
        z = {k: np.zeros_like(v) for k, v in self.z.items()}
        values, curves = features(z)
        self.assertTrue(np.isfinite(curves).all())
        for m in values:
            result, score, _ = policies(None, m, None, self.model)
            self.assertIsNone(result["principal"])
            self.assertTrue(score["loss"])

    def test_duplicate_input(self):
        data = json.loads((B / "Transferencia.json").read_text())
        dup = {}
        for r in data:
            pred = predict(r["m"], self.visual[r["key"]]["x"], self.model)
            if r["sha"] in dup:
                self.assertEqual(dup[r["sha"]]["loss"], pred["loss"])
                self.assertAlmostEqual(
                    dup[r["sha"]]["finish"], pred["finish"], places=4
                )
            dup[r["sha"]] = pred
        self.assertEqual(len(data) - len(dup), 2)

    def test_deceleration(self):
        m = {
            "eligible": True,
            "valid": True,
            "t": 8.5,
            "clock": 8.7,
            "rank": 0.96,
            "coherence": 0.82,
            "worstDrop": 0.03,
            "crossMargin": 0.001,
            "start": 4,
        }
        p = {"long": 0.9, "finish": 1.5, "loss": False, "codec": 0.55}
        self.assertTrue(long_gate(m, p))
        for change in (
            {"worstDrop": 0.001},
            {"crossMargin": -0.001},
            {"clock": 7.99},
            {"rank": 0.6},
        ):
            self.assertFalse(long_gate(dict(m, **change), p))
        old = {"base": None, "mezcla": None}
        v, _ = choose(old, m, p, "principal")
        self.assertIsNone(v["t"])
        self.assertEqual(display(v), "≥8 s · solo categoría")
        for x in ({"codec": None}, {"loss": True}):
            self.assertIsNone(choose(old, m, dict(p, **x), "principal")[0])

    def test_optical_veto(self):
        m = {"optical": -3, "signal": -1}
        self.assertTrue(veto(m, {"finish": -0.5}))
        self.assertFalse(veto(dict(m, optical=0), {"finish": -0.5}))
        self.assertFalse(veto(m, {"finish": 0.5}))

    def test_category_preserved(self):
        old = {"mezcla": {"side": -1, "t": 7.83, "at": 12}}
        m = {"valid": True, "optical": -3, "clock": 8.1, "t": 7.92}
        self.assertEqual(combine(old, m, {"corrected": 8.7}), old["mezcla"])
        self.assertEqual(combine(old, m, {"corrected": 7.4})["at"], 12)


if __name__ == "__main__":
    unittest.main()
