"""Comprobaciones locales que no requieren vídeos privados."""

import json
import unittest
from unittest.mock import patch

import diagnostico as diag
import numpy as np
from recortes82 import public_examples, summarize, windows


class Casos(unittest.TestCase):
    def test_conflicto_de_direccion_y_visibilidad(self):
        # Probar la regla de combinación aislada sin simular vídeos.
        t = np.arange(110) / 30.0
        vis = np.full((len(t), 3), 0.1)

        def check(events):
            with (
                patch.object(
                    diag, "original", return_value=dict(motivo="sin retirada")
                ),
                patch.object(diag, "visibility", return_value=(t, vis)),
                patch.object(diag, "onset", return_value=1.1),
                patch.object(diag, "event_list", return_value=events),
            ):
                return diag.diagnose(t, None)

        out = check([])
        self.assertIsNone(out["candidatosMovimientoS"]["conjunto"])
        self.assertIsNone(out["ventanas"]["posteriorInsuficiente"])
        self.assertTrue(out["ventanas"]["duracionTotalInsuficiente"])
        event = dict(
            inicioMovimientoS=1.2,
            visibilidad="aumenta",
            flujo=dict(local=True, direccion="hacia centro", primerPasoS=1.3),
        )
        self.assertIsNone(check([event])["candidatosMovimientoS"]["conjunto"])
        event["flujo"]["direccion"] = "hacia borde"
        self.assertIsNone(check([event, event])["candidatosMovimientoS"]["conjunto"])
        out = check([event])
        self.assertEqual(out["candidatosMovimientoS"]["conjunto"], 1.2)
        self.assertTrue(out["ventanas"]["posteriorInsuficiente"])
        self.assertNotIn("t90", json.dumps(out, allow_nan=False).lower())

    def test_no_apertura_sin_dos_votos(self):
        t = np.arange(3 * 30) / 30
        u = t[::3]
        v = np.zeros((len(u), 3))

        def check():
            with (
                patch.object(diag, "peaks", return_value=[(26, 30)]),
                patch.object(diag, "relative_motion", return_value={}),
            ):
                return diag.event_list(t, None, u, v)[0]["visibilidad"]

        v[11:, 0] = 1.0
        self.assertEqual(check(), "incierto")
        v[11:, 1] = 1.0
        self.assertEqual(check(), "aumenta")
        v[:] = 1.0 - v
        self.assertEqual(check(), "disminuye")

    def test_reloj(self):
        with self.assertRaises(ValueError):
            diag.diagnose([1.0, 1.0] * 10, None)

    def test_recortes(self):
        path, _, _, start = next(public_examples())
        t, x = diag.decode(path)
        cut = {k: (u, y, r) for k, u, y, r in windows(t, x, start)}
        self.assertEqual(len(cut), 8)
        self.assertEqual(sum(v[2] is None for v in cut.values()), 3)
        u, y, r = cut["breve360"]
        self.assertAlmostEqual(u[0], 0.0)
        self.assertAlmostEqual(r, 1.4, delta=0.06)
        out = diag.diagnose(u, y)
        text = json.dumps(out, allow_nan=False)
        self.assertNotIn(str(path), text)
        self.assertNotIn("t90", text.lower())
        self.assertTrue(out["ventanas"]["duracionTotalInsuficiente"])
        q = summarize([dict(mano=0, ref=r, **out["candidatosMovimientoS"])], "conjunto")
        self.assertEqual(q["candidatos"] + q["abstenciones"], 1)
        json.dumps(q, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
