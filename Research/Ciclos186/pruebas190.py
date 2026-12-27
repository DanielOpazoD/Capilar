"""Pruebas estructurales con señales inventadas y pesos aleatorios."""

import unittest
import numpy as np
import torch
from train189 import Net, objective
from inferir189 import phase188
from unittest.mock import patch
from comparar191 import report, examine, ablate, compare


class Tests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(17)
        torch.set_num_threads(1)
        self.x = torch.randn(4, 38, 92)

    def test_no_futuro_en_la_prediccion(self):
        with torch.no_grad():
            m = Net(6).eval()
            for i in (3, 11, 25, 33):
                v = self.x.clone()
                v[:, i + 1 :] += torch.randn_like(v[:, i + 1 :]) * 50
                a = m.forecast(self.x)[1]
                b = m.forecast(v)[1]
                self.assertTrue(torch.equal(a[:, : i + 1], b[:, : i + 1]))

    def test_aislamiento(self):
        with torch.no_grad():
            for j in range(0, 8, 2):
                m = Net(j).eval()
                torch.testing.assert_close(
                    m(self.x)[:1], m(self.x[:1]), atol=2e-6, rtol=1e-5
                )
                y = self.x.clone()
                y[:, :, 66:] *= -1
                self.assertEqual(torch.equal(m(y), m(self.x)), j < 6)

    def test_gradiente(self):
        for j in (0, 2, 4, 6):
            m = Net(j)
            y = torch.tensor(
                [
                    [1.0, 5.0, 1.0],
                    [0.0, -1.0, -1.0],
                    [0.0, -1.0, -1.0],
                    [1.0, 1.0, -1.0],
                ]
            )
            objective(m, self.x, y, torch.arange(4)).backward()
            self.assertEqual(m.change.weight.grad is not None, j >= 4)
            self.assertTrue(
                all(
                    torch.isfinite(p.grad).all()
                    for p in m.parameters()
                    if p.grad is not None
                )
            )

    def test_fase(self):
        v = np.zeros((1, 75, 66), "f")
        p = np.zeros((1, 3, 39), "f")
        p[:, :, 0] = 0.4
        p[:, :, 37] = 0.35
        p[:, :, 38] = 0.25
        with patch("inferir189.infer", return_value=(p, None)):
            q = phase188(v)
        np.testing.assert_allclose(q[0, [0, 1, 37, 38]], [0.2, 0.2, 0.35, 0.25])
        self.assertAlmostEqual(float(q.sum()), 1)

    def test_limite(self):
        r = dict(
            key="uno", seed=1, T=2.0, start=2.0, a=dict(t90=1.5, at=5.0, onset=2.0)
        )
        self.assertEqual(report([r], "a")["hit"], 0)
        self.assertEqual(report([], "a")["valid"], 0)
        r["a"]["at"] = 3.9
        self.assertTrue(compare(r, "a")[1])
        r["T"] = None
        self.assertTrue(compare(r, "a")[1])

    def test_comparador(self):
        rows = []
        for name, hands, n, positions in [
            ("173", 96, 10, [0, 2, 6, 7]),
            ("deriva", 48, 4, [0, 2]),
            ("estres", 96, 8, [0, 2, 4, 6]),
        ]:
            for j in range(hands):
                for slot in range(n):
                    cross = slot in positions
                    event = dict(t90=6.0, at=11.0, onset=1.1) if cross else None
                    d = dict(
                        seed=f"{name}{j}" if name != "estres" else 9500001 + j,
                        key=str(len(rows)),
                        slot=slot,
                        bank=name,
                        T=6.0 if cross else None,
                        start=1.0,
                        contrast=1 if j < 48 else 3,
                        route190="178" if event else "sin cifra",
                    )
                    d.update({k: event for k in ["178", "182", "184", "190"]})
                    d["predictions"] = {
                        k: [1 / 39] * 39
                        for k in (
                            "uniforme",
                            "pareada",
                            "pronostico",
                            "angular",
                            "conjunto",
                            "doble",
                        )
                    }
                    d["errorForecast"] = [1, 2]
                    rows.append(d)
        extra = [r | dict(seed=idx // 4) for idx, r in enumerate(rows[:192])]
        self.assertFalse(examine(rows, extra)["promote"])
        self.assertEqual(ablate(rows)["base"]["doble"]["pairs"], 192)


if __name__ == "__main__":
    unittest.main()
