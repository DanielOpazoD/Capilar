"""Pruebas de contrato, seguridad y paridad entre inferencia aislada y por lotes."""

import unittest
import numpy as np
import pruebas262
from regla268 import decide
from acuerdo264 import event
from calibrar268 import alternatives
from zonas266 import groups
from lector268 import batch, show
from rutas264 import BUILD, ROOT, read
from metricas269 import summary


class Tests(unittest.TestCase):
    def setUp(self):
        fix = pruebas262.Policy()
        fix.setUp()
        self.a, self.d, self.q = fix.a, fix.d, fix.q
        self.a.update(proposed=np.array([7.1]), from256=np.array([True]))
        self.check = np.array([[[0.97, 0.02, 0.01]] * 4])
        self.c = np.zeros((1, 11))
        self.c[:, 1] = 1
        self.dt = np.zeros(1)
        self.rule = (
            read(ROOT / "Regla268.json")
            if (ROOT / "Regla268.json").exists()
            else alternatives()["moderada"]
        )

    def outcome(self):
        return decide(
            self.a, self.d, self.q, self.d["z"], self.check, self.c, self.dt, self.rule
        )[0][0]

    def test_admit(self):
        self.assertTrue(self.outcome())

    def test_veto(self):
        self.a["veto"][:] = True
        self.assertFalse(self.outcome())

    def test_motion(self):
        self.a["available"][:] = False
        self.assertFalse(self.outcome())

    def test_late(self):
        self.check[:, 2] = [0.1, 0.8, 0.1]
        self.assertFalse(self.outcome())

    def test_boundary(self):
        self.c[:, 2] = 0.1
        self.assertFalse(self.outcome())

    def test_spread(self):
        self.c[:, 2] = 0.09
        self.c[:, 5] = 0.02
        self.assertFalse(self.outcome())

    def test_conflict(self):
        self.dt[:] = 0.4
        self.assertFalse(self.outcome())

    def test_stop(self):
        self.d["z"][:, 6] = 0.4
        self.assertFalse(self.outcome())

    def test_nan(self):
        self.check[:, 1] = np.nan
        self.assertRaises(ValueError, self.outcome)

    def test_old(self):
        self.a["admitted"][:] = True
        self.c[:, 2] = 0.14
        self.assertTrue(self.outcome())

    def test_common(self):
        e = dict(at=10, t90=7)
        self.assertIs(event({"256": e, "262": e}), e)
        self.assertIsNone(event({"256": e, "262": None}))
        self.assertRaises(ValueError, event, {"256": e, "262": dict(e, at=10.5)})

    def test_disjoint(self):
        np.testing.assert_array_equal(
            np.sort(np.concatenate([g for pair in groups() for g in pair])),
            np.arange(150),
        )

    def test_uncertainty(self):
        self.assertEqual(show({"268": {"t90": 8.3}}), "≥8 s")
        self.assertNotIn("≥", show({"268": None, "via": "esperar"}))

    def test_counts(self):
        rows = [
            dict(
                T=t,
                key=str(j),
                start=1,
                k=dict(t90=7.5, onset=1, at=at) if at else None,
            )
            for j, (t, at) in enumerate(
                [(None, 9), (7, 7), (7, 10), (7.1, 10), (7.2, None)]
            )
        ]
        r = summary(rows, "k")
        self.assertEqual((r["hit"], r["valid"], r["positive"], r["fp"]), (1, 2, 4, 2))

    @unittest.skipUnless((ROOT / "Sello.json").exists(), "Requiere pesos sellados")
    def test_one(self):
        import torch
        from reticula264 import raw

        torch.set_num_threads(1)
        # Solo perfiles de desarrollo. Conservar las entradas disponibles.
        paths = [BUILD / "ciclos246/ajuste.npz", BUILD / "ciclos252/dev.npz"]
        d, a = map(np.load, paths)
        idx = np.array([25, 177, 302])
        state = {
            k: d[k][idx] for k in d.files if d[k].ndim and len(d[k]) == len(d["t"])
        }
        state.update(
            profile=a["x"][idx],
            aux=a["aux"][idx],
            color=a["color"][idx],
            start=np.ones(3),
            geom=np.array([True, True, False]),
        )
        x = raw("dev")[idx]
        outcomes = batch(state, x)
        self.assertIsNone(outcomes[2]["268"])
        for j, r in enumerate(outcomes):
            item = batch(
                {k: v[j : j + 1] for k, v in state.items() if k not in ("target", "g")},
                x[j : j + 1],
            )[0]
            for k in ["256", "262", "264", "268"]:
                self.assertEqual(bool(r[k]), bool(item[k]))
            np.testing.assert_allclose(r["scores"], item["scores"], atol=1e-4)


if __name__ == "__main__":
    unittest.main()
