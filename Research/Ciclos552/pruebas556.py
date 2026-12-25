"""Pruebas de integración desde píxeles. Necesita las tomas sintéticas locales."""

import json
import unittest

import numpy as np

from campos552 import HERE, bank, frames
from lectura556 import research
from matrices552 import prepared, times
from nivel552 import T, truncate
from sensibilidad556 import uncompensate


class Verifications(unittest.TestCase):
    def test_identity(self):
        z, _, _ = prepared(31074001)
        z[:, :, 81:84] = 0
        out = uncompensate(z)
        self.assertTrue(np.array_equal(z[:, :, 81:], out[:, :, 81:]))
        a = out[:, :, :81].reshape(len(z), len(T), 9, 9)
        np.testing.assert_allclose(
            a[:, :, :, 3], np.clip(a[:, :, :, 2] - a[:, :, :, 1], -6, 6), atol=1e-5
        )
        x = truncate(z, [2])
        np.testing.assert_allclose(uncompensate(x), truncate(out, [2]))
        self.assertFalse(np.any(uncompensate(x)[:, T > 2]))

    def test_input(self):
        with np.load(HERE / "Replica-archivo.npz", allow_pickle=False) as q:
            ids = np.r_[
                np.flatnonzero(np.isfinite(q["robust"]) & ~np.isfinite(q["old"]))[:1],
                np.flatnonzero(
                    np.isfinite(q["original"]) & q["control"] & ~np.isfinite(q["old"])
                )[:1],
            ]
            self.assertEqual(len(ids), 2)
            from campos552 import ROOT

            for i in ids:
                s = int(q["seed"][i])
                root = ROOT / "ciclos540/banco"
                r = json.loads((root / f"meta/{s}.json").read_text())[i % 9]
                pre = times(s)[0]
                movie = frames(
                    root / "clips" / (r["key"] + ".mp4"),
                    round(30 * (r["start"] - pre)),
                    round(30 * (pre + 4)) + 1,
                )
                got = research(movie)
                for k, t in [
                    ("robust", "t90Experimental556R"),
                    ("original", "t90Experimental556"),
                    ("old", "t90Base544"),
                ]:
                    if np.isfinite(q[k][i]):
                        self.assertAlmostEqual(got[t], q[k][i], places=3)
                    else:
                        self.assertIsNone(got[t])
                self.assertEqual(got["corte"], 2.0)
                self.assertEqual(len(got["seguimiento"]["zonas"]), 9)
                self.assertGreater(got["seguimiento"]["tiempoVisto"], 3.5)

    def test_short_cli(self):
        from lector556 import measure

        s = 31095025
        b = bank(s)
        row = json.loads((b / f"meta/{s}.json").read_text())[1]
        pre, post = times(s)
        clip = frames(
            b / "clips" / (row["key"] + ".mp4"),
            round(30 * (row["start"] - pre)),
            round((pre + post) * 30) + 1,
        )
        got = measure(clip)
        with np.load(HERE / "Repetir-control.npz", allow_pickle=False) as f:
            ref = f["corto_pred"][
                (f["corto_seed"] == s)
                & (f["corto_case"] == "llega")
                & (f["corto_crf"] == 18)
            ]
        self.assertEqual(len(ref), 1)
        self.assertAlmostEqual(float(ref[0]), got["t90"], places=4)

    def test_full_prefix(self):
        # Mismo pronóstico por zona al suprimir las muestras no visibles de la película.
        s = 31095025
        b = bank(s)
        r = json.loads((b / f"meta/{s}.json").read_text())[1]
        pre = times(s)[0]
        start = round(30 * (r["start"] - pre))
        path = b / "clips" / (r["key"] + ".mp4")
        a = research(frames(path, start, round(30 * (pre + 2.2)) + 1))
        c = research(frames(path, start, round(30 * (pre + 6)) + 1))
        self.assertIn("observacion", a)
        self.assertEqual(a["observacion"], c["observacion"])
        for key in ("t90Experimental556R", "t90Experimental556"):
            self.assertEqual(a[key], c[key])


if __name__ == "__main__":
    unittest.main(verbosity=2)
