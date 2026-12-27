"""Casos límite de la decisión y del balance entre cifras y falsas alarmas."""

import unittest

import numpy as np
from perfil656 import FIELDS

import color660
import decision663
from lecturas665 import compare


class Evidence(unittest.TestCase):
    def test_safety(self):
        n = 13

        def vector(val):
            return np.full(n, val)

        prior = vector(np.nan)
        prior[-3:] = [2.0, 7.99, 5.5]
        ok = vector(True)
        ok[1] = False
        prev = vector(np.nan)
        prev[2] = 5.0
        d = {"score": vector(4.0), "mixed": vector(-3.0), "t": vector(6.0)}
        j = {**d}
        m = {**d, "valid": vector(True)}
        k = {
            **d,
            "minT": vector(5.9),
            "maxT": vector(6.1),
            "peak": vector(0.03),
            "maxPost": vector(0.05),
        }
        v = {
            **d,
            "tMax": vector(6.1),
            "postMax": vector(0.05),
            "tissueMin": vector(11.0),
            "tissueMax": vector(16.0),
            "relative": vector(4.0),
            "relativeMin": vector(2.0),
            "full": vector(3.0),
            "onsetPeak": vector(0.1),
        }
        w = {
            **m,
            "rival": vector(3.0),
            "hard": vector(3.0),
            "vote": vector(3.0),
            "t": vector(6.0),
        }
        r = np.zeros((n, len(FIELDS)))
        c = np.zeros((n, len(color660.FIELDS)))
        v["tissueMin"][3] = -1.0
        v["relativeMin"][4] = -0.001
        c[5, color660.FIELDS.index("hybrid_end")] = 0.02
        r[6, FIELDS.index("orthExcess")] = 0.08
        w["t"][7] = 8.02
        k["maxPost"][8] = 0.7
        w["t"][9] = np.nan
        w["t"][-2:] = [8.0, 8.001]
        out = decision663.combine(
            d,
            j,
            m,
            prev,
            vector(np.nan),
            vector(np.nan),
            prior,
            ok,
            d,
            k,
            k,
            r,
            v,
            c,
            w,
        )
        self.assertEqual(tuple(out), decision663.MODES)
        np.testing.assert_equal(out["657P"], prior)
        np.testing.assert_allclose(
            out["663C"], [6.0] + [np.nan] * 9 + [2.22, 7.9955, 5.5]
        )
        self.assertTrue(
            all(
                np.all((a[np.isfinite(a)] > 0) & (a[np.isfinite(a)] <= 8))
                for a in out.values()
            )
        )

    def test_swap_is_a_new_alarm(self):
        records = [
            dict(caso=k, T90=t, **{"657P": a, "663C": b})
            for k, t, a, b in (
                ("llega", 4.0, 4.0, 4.5),
                ("llega", 5.0, "", 5.25),
                ("sombra", "", 6.0, ""),
                ("mixta", "", "", 6.0),
                ("pendiente", "", "", 7.99),
            )
        ]
        totals = compare(records, "663C")
        self.assertEqual(totals["cambioAciertos"], 0)
        for key in [
            "fp",
            "fpNuevos",
            "fpEvitados",
            "anticipacionesNuevas",
            "aciertosNuevas",
            "empeoran",
        ]:
            self.assertEqual(totals[key], 1)


if __name__ == "__main__":
    unittest.main()
