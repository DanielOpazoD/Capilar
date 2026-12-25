"""Pruebas complementarias en desarrollo con las dos tandas de GPU."""

import json
import unittest

import numpy as np
from nivel552 import T as OLD

from camara558 import GROUPS, T, bank, extract, prev, times
from densidad561 import read
from lecturas561 import measure, panel, potential
from optica559 import load
from paneles558 import BLOCKS
from secuencia560 import clip, limits, predict, setdata


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d, a = panel("ajuste")
        cls.z = a[:9]
        cls.d = dict(old=d["old"][:9], ab=d["ab"][:9], m=d["m"][:9], dt=d["dt"][:9])

    def test_masks(self):
        from referencia562 import truth

        a = setdata("margen")
        self.assertTrue(len(truth(a, 8)["visible"]) == 64 * 9)
        self.assertRaises(AssertionError, truth, dict(hands=GROUPS["ensayo"]), 8)
        self.assertRaises(AssertionError, truth, dict(hands=BLOCKS["forma"]), 8)

    def test_causal(self):
        z = self.z
        other = z.copy()
        other[:, T > 6] = np.random.default_rng(531).normal(size=other[:, T > 6].shape)
        for model, n in [(potential, 120), (predict, 60)]:
            a = model(z[:, :, :n])
            b = model(other[:, :, :n])
            np.testing.assert_allclose(a[:, T <= 6], b[:, T <= 6], rtol=0, atol=1e-6)

    def test_cutoff(self):
        d = self.d
        ends = limits(d, 6)
        a = measure(d, self.z, ends)
        r = dict(
            d,
            old=np.where(
                OLD[None, :, None] <= ends[:, None, None] + 1e-5, d["old"], 555.0
            ),
        )
        b = measure(r, clip(self.z, ends), ends)
        for key in a:
            np.testing.assert_equal(a[key], b[key])

    def test_reextract(self):
        # Comprobar la lectura de un MP4 físicamente truncado, desde la primera imagen del fragmento.
        s = 31104014
        row = json.loads((bank(s) / f"meta/{s}.json").read_text())[0]
        pre = round(times(s)[0] * 30)
        movie = prev.frames(
            bank(s) / "clips" / (row["key"] + ".mp4"),
            round(row["start"] * 30) - pre,
            pre + 181,
        )
        x, r, d, p, m, bg = extract(movie)
        z, ab, meta = load(s)
        assert abs(m["onset"] - meta[0]["onset"]) < 1e-5
        from nivel552 import IX, fixed

        from camara558 import J
        from densidad561 import increments
        from optica559 import features

        ok = T <= movie[-1][-1] - m["onset"] + 1e-5
        x[IX[J][~ok], 140] = T[~ok]
        shape = fixed(x[None], r[None], d[None])
        np.testing.assert_allclose(shape, ab[:1], atol=1e-5)
        u = features(x[None], r[None], shape, bg[None])
        u = increments(x[None], r[None], shape, u)
        np.testing.assert_allclose(u[0, ok], read(s)[0, ok], atol=1e-5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
