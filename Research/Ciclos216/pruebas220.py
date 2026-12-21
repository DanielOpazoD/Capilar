import unittest
import torch
import numpy as np
from rutas216 import ROOT
from cierres219 import run, pad
from metricas221 import report
from rescate217 import predict, decide
from prefijos219 import tracking
from lector220 import display
from inferir216 import infer


class Checks(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)

    def test_timing(self):
        rows = [
            dict(key=k, seed=k, start=1, T=t, x=dict(onset=1, at=3, t90=1.5))
            for k, t in enumerate([None, 2.1, 2, 1.99])
        ]
        z = report(rows, "x")
        self.assertEqual((z["valid"], z["hit"], z["fp"]), (2, 1, 2))

    def test_boundaries(self):
        self.assertEqual(display({"220": {"t90": 8.0}}, "220"), "≥8 s")
        self.assertTrue(display({"220": None}, "220").startswith("Sin cifra"))

    def test_prefix(self):
        seq = np.random.default_rng(120).uniform(25, 220, (39, 150, 4)).astype("e")
        seq[:, :, 3] = 0.9
        batch = np.stack([pad(seq[: k + 1]) for k in [6, 13, 22, 38]])
        check = run(batch, [1.0] * 4, [6, 13, 22, 38])
        for slot in ("trace", "prior"):
            for row in check:
                np.testing.assert_allclose(
                    row[slot], check[-1][slot][: row["n"]], atol=1e-6, rtol=0
                )

    def test_static(self):
        s, why = tracking(np.arange(300) / 30, np.zeros((300, 80, 48, 3), dtype="u1"))
        self.assertIsNone(s)
        self.assertEqual(why, "sin retirada")

    def test_veto(self):
        x = dict(
            low=np.array([4.0, 4.0]),
            precision=np.ones(2),
            delay=np.zeros(2),
            risk=np.zeros(2),
            oldscore=np.full((2, 4), 5.0),
        )
        rule = dict(
            corroborate=3.0, floor=1.0, bound=4.0, delta=0.3, support=1.0, hit=1.0
        )
        new = decide(
            x,
            np.array([True, False]),
            np.array([[2.0, 4.0, 4.0], [5.0, 4.0, 4.0]]),
            rule,
        )
        self.assertEqual(new.tolist(), [False, True])

    def test_serialized(self):
        if not (ROOT / "Regla217.json").exists():
            self.skipTest("pendiente de pesos")
        x = np.zeros((2, 38, 92), dtype="f")
        n = infer(x)
        z = predict(
            x, n, np.array([True, False]), np.ones(2), np.zeros((2, 4)), np.ones((2, 4))
        )
        self.assertTrue(np.isfinite(z[2]).all())
        np.testing.assert_allclose(z[2][0], z[2][1], atol=1e-5)


if __name__ == "__main__":
    unittest.main()
