"""Ensayos de integración sin tomar datos de los bancos de examen."""

import unittest

import numpy as np
import torch

from lector322 import batch, missing, sanitize, show
from regla322 import anatomy, parameters, propose
from senal321 import evidence, predict
from train318 import twin_loss


def extra(t=6.3):
    return {"244": None, "316": {"t90": t}, "310": None}


def good(**changes):
    s = {
        "status": "ok",
        "advantage": -1.1,
        "displacement": 1.0,
        "expectedOld": 2.0,
        "radius": 19.0,
        "date": 6.4,
        "floor": 0.98,
        "upper": 6.9,
        "lower": 5.9,
        "prob": 0.999,
        "risk": 0.03,
        "variation": 0.03,
        "guard": 0.86,
        "sd": 0.1,
        "response": 1.0,
        "score": 0.86,
        "t0": 6.45,
        "t3": 6.35,
    }
    s.update(changes)
    return s


class Tests(unittest.TestCase):
    def test_discard_labels(self):
        r = sanitize(
            {
                "seed": 12,
                "arm": "luz",
                "target": 6.3,
                "key": "123",
                "T": 6.3,
                "ceiling": 0.1,
                "244": None,
            }
        )
        self.assertFalse(set(r) & {"seed", "arm", "target", "key", "T", "ceiling"})
        with self.assertRaises(ValueError):
            evidence(np.zeros((1, 38, 92)), [{"T": 3.0}], [None])
        with self.assertRaises(ValueError):
            batch({"seed": 1}, None, None)

    def test_bad(self):
        with self.assertRaises(ValueError):
            predict(np.full((1, 38, 92), np.nan))
        self.assertIsNone(missing()["322"])

    def test_stop(self):
        self.assertIsNone(propose(extra(), good(prob=0.18), {})[0])
        self.assertIsNone(propose(extra(), good(risk=0.15), {})[0])

    def test_admit(self):
        t, route, _ = propose(extra(), good(), {})
        self.assertEqual(route, "adicional")
        self.assertLess(abs(t - 6.3), 0.15)

    def test_ambiguous_center(self):
        for x in [
            good(status="registro"),
            good(displacement=15.0),
            good(advantage=4.0),
        ]:
            self.assertFalse(anatomy(x))
            self.assertIsNone(propose(extra(), x, {})[0])

    def test_ambiguity_time(self):
        self.assertIsNone(propose(extra(), good(upper=8.15), {})[0])
        self.assertIsNone(propose(extra(), good(date=7.15), {})[0])
        self.assertIsNone(propose(extra(), good(response=0.05), {})[0])

    def test_fast(self):
        self.assertEqual(
            propose({"244": {"t90": 1.9}, "316": {"t90": 1.9}}, {}, {})[0], 1.9
        )

    def test_limit(self):
        self.assertEqual(show(8.1), "≥8 s")
        self.assertEqual(show(8.0), "≥8 s")

    def test_prior_veto(self):
        self.assertIsNone(propose({"244": {"t90": 6.6}, "316": None}, good(), {})[0])

    def test_equal(self):
        # La posición en un lote no puede revelar qué miembro de un par se evalúa.
        x = np.random.default_rng(82).normal(size=(2, 38, 92)).astype("f")
        y = predict(x[[0, 1, 0]])
        np.testing.assert_allclose(y[0], y[-1], atol=1e-5)
        np.testing.assert_allclose(y[0], predict(x[:1])[0], atol=1e-5)

    def test_controls_no_date(self):
        t = torch.tensor([6.0, 7.0, 4.0, 8.0], requires_grad=True)
        p = torch.zeros(4)
        z = twin_loss(
            (p, t, None, None, None, None, None, p), torch.tensor([[6.2, 7.6]]), 3
        )
        z.backward()
        self.assertTrue(torch.equal(t.grad[2:], torch.zeros(2)))
        self.assertNotEqual(t.grad[0].item(), 0.0)

    def test_timing(self):
        c = parameters()
        self.assertEqual(set(c["calibration"]), {"late", "other"})
        self.assertGreater(c["model"]["n"], 100)
        self.assertTrue(
            all(v["n"] > 0 and v["multiplier"] > 0 for v in c["calibration"].values())
        )


if __name__ == "__main__":
    unittest.main()
