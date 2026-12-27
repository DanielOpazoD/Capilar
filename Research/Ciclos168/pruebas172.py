"""Pruebas independientes de pesos y del examen de manos nuevas."""

import unittest
from unittest.mock import patch
import numpy as np
import torch
from reconstruir168 import temporal, audit_at, AXIS
from reloj171 import veto
from intervencion168 import splice
from lector172 import finalize, explain
from r170.red170 import Net, compression
from confiar169 import screen


def traces(n=2):
    v = np.ones((n, 4, 38))
    pmf = np.zeros((n, 4, 39))
    pmf[:, :, 18] = 1
    step = np.where(AXIS < 5, -3.0, 3.0) * v
    level = 0.1 - step * 0.015
    return dict(
        now=level,
        instant=step,
        level=level,
        tail=level - level[:, :, -1:],
        sd=0.01 * v,
        pmf=pmf,
        sustain=step,
        state=step,
    )


class Pattern(unittest.TestCase):
    def test_no_cross(self):
        r = traces()
        r["pmf"][:] = 0
        r["pmf"][:, :, 38] = 1
        z = temporal(r)
        self.assertTrue(np.isfinite(z["when"]).all())
        self.assertFalse(z["p"].any())

    def test_first_three(self):
        r = traces()
        r["instant"][1, :, 19] = -5
        self.assertEqual(temporal(r)["causal"][:, 0].tolist(), [5.0, 5.5])

    def test_one_flash(self):
        r = traces()
        r["instant"][:] = -6
        r["instant"][:, :, 23] = 6
        self.assertTrue((temporal(r)["causal"] == 10).all())

    def test_after(self):
        r = traces()
        z = temporal(r)
        c = np.array([3.0, 5.0])
        q = audit_at(c, r, False)
        self.assertEqual(veto(q, z, c).tolist(), [True, False])

    def test_tail(self):
        r = traces()
        r["level"][:, :, 18:] = np.linspace(0.097, 0.03, 20)
        r["tail"] = r["level"] - r["level"][:, :, -1:]
        q = audit_at(np.array([5.0, 5.0]), r, False)
        self.assertTrue((q["remaining"] > 0).all())
        self.assertTrue((q["excess"] < 0).all())

    def test_no_treatment_for_missing(self):
        result, records = finalize(
            None,
            None,
            None,
            None,
            None,
            None,
            np.array([True, True]),
            None,
            None,
            [None, dict(accepted=False)],
            None,
            None,
            False,
        )
        self.assertEqual(result, [None, None])
        self.assertEqual(records, result)
        self.assertIn("Sin seguimiento", explain({}))

    def test_domain(self):
        r = traces()
        r["state"][:, 1::2] = -4
        self.assertTrue(
            (temporal(r, True)["state"] < temporal(r, False)["state"]).all()
        )

    def test_control(self):
        x = np.ones((38, 244))
        y = x * 2
        batch, n = splice(x, y, 5.93333)
        self.assertTrue(AXIS[n - 1] + 0.125 <= 5.93333 < AXIS[n] + 0.125)
        self.assertTrue((batch[:, :n] == 1).all())
        self.assertTrue((batch[1, n:] == 2).all())

    def test_consistent_compression(self):
        x = torch.randn(96, 38, 244)
        y = torch.randn(564, 38, 66)
        self.assertTrue(torch.equal(x, compression(x, y, y, 4)))
        self.assertTrue(
            torch.equal(x[:, :, :178], compression(x, y, -y, 2)[:, :, :178])
        )

    def test_forward_temporal(self):
        torch.manual_seed(172)
        x = torch.randn(1, 38, 244).repeat(2, 1, 1)
        x[1, 22:] = 0
        net = Net(4).double().eval()
        with torch.inference_mode():
            *_, f = net(x.double())
            torch.testing.assert_close(f[0, :22], f[1, :22], rtol=0, atol=1.0e-12)
            z = net.retrospective(f)[0]
            self.assertGreater(abs(z[0, :22] - z[1, :22]).max(), 1.0e-6)

    def test_auto_reject(self):
        d = dict(
            strict=np.array([False, True]),
            persistent=np.ones(2, bool),
            previous=np.ones(2, bool),
            past=np.ones(2, bool),
        )
        u = temporal(traces())
        u.update(domain=-np.ones(2))
        u["p"][1] = 0.2
        with (
            patch("confiar169.features", return_value=None),
            patch("confiar169.scores", return_value={"test": np.zeros(2)}),
            patch("confiar169.evidence", return_value=u),
        ):
            mask, _ = screen(
                d,
                None,
                None,
                dict(
                    domain=dict(mov={}),
                    gate=dict(name="test", group="confirmed", model={}, cut=0),
                ),
                False,
            )
        self.assertEqual(mask.tolist(), [False, False])


if __name__ == "__main__":
    torch.set_num_threads(1)
    unittest.main()
