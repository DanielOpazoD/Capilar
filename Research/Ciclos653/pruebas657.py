"""Decisión retrospectiva, sin usar los controles o sus etiquetas como entradas."""

import unittest

import huella647
import inferir631
import inferir638
import inferir645
import lector627
import numpy as np
import torch
from datos602 import generate

import decision657
import fusion656
import inferir654
import perfil656


class Guard(unittest.TestCase):
    def test_pair(self):
        # La salida de un perfil no puede depender de si se calcula otro en paralelo.
        torch.set_num_threads(1)
        _, signals = generate(("general", 927622))
        seen = []

        def record(a, f, args, parts, mode):
            g, _ = inferir631.predict(*args)
            h, _ = inferir638.predict(*args)
            k, _ = inferir645.predict(*args)
            s = huella647.spatial(args[0])
            u, _, _ = inferir654.predict(*args, compare=True)
            r = perfil656.extract(*args)
            result = decision657.candidates(a, f, g, h, k, s, u, r)
            for name in u:
                if name.startswith("control_"):
                    u[name][:] = np.nan
            checked = decision657.candidates(a, f, g, h, k, s, u, r)
            doubled = lambda v: {k: np.concatenate([arr, arr]) for k, arr in v.items()}
            twice = decision657.candidates(
                *map(doubled, [a, f, g, h, k]),
                np.vstack([s, s]),
                doubled(u),
                np.vstack([r, r]),
            )
            self.assertEqual(tuple(checked), decision657.MODES)
            for name in result:
                np.testing.assert_allclose(result[name], checked[name])
                np.testing.assert_allclose(twice[name], np.repeat(result[name], 2))
            seen.append(True)
            return result["648S"][0], parts, {}

        lector627.process(
            *(signals[key][0] for key in ("z", "q", "pos")), "648S", record
        )
        self.assertTrue(seen)

    def test_guards(self):
        # Las únicas admisiones posibles serían las filas 0 y 6.
        base = np.full(7, np.nan)
        base[6] = 5
        t = np.full(7, 4.0)
        previous = base.copy()
        previous[1] = 4
        b641 = base.copy()
        b641[2] = 4
        ok = np.ones(7, bool)
        ok[3] = False
        high = np.full(7, 14.0)
        d = {"t": t, "score": high, "vote": high, "mixed": -high}
        j = {"t": t, "score": high, "rival": high, "vote": high}
        u = dict.fromkeys(fusion656.KEYS[-1].split(), np.full(7, 0.001))
        u.update(t=t, minT=t, maxT=t, score=high)
        u["maxT"] = t.copy()
        u["maxT"][4] = 8.19
        m = dict(j, valid=np.ones(7, bool))
        m["t"] = t.copy()
        m["t"][5:] = 8.2
        result = decision657.combine(
            base,
            previous,
            b641,
            ok,
            d,
            j,
            u,
            j,
            {"confianza": high},
            u,
            m,
            np.zeros((7, len(perfil656.FIELDS))),
        )
        for name, answer in result.items():
            self.assertTrue(np.isnan(answer[1:6]).all(), name)
            self.assertEqual(answer[6], 5)
        self.assertTrue(any(np.isfinite(t[0]) for t in result.values()))


if __name__ == "__main__":
    unittest.main()
