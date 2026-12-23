"""Controles de identidad por video y de sensibilidad al cambio de luz."""

import sys
import unittest

import numpy as np

from luz378 import _COEF, CHANNELS, WIDTH, _chroma, extract


def synthetic(n=2):
    return {
        "valid": np.ones(n, bool),
        "noise": np.ones(n) * 0.6,
        "ref": np.zeros((n, 38, 15)),
        "confidence": np.tile([1.0, 0.0, 0.0, 4.0], (n, 38, 1)),
        "g": np.zeros((n, 38, 13)),
        "b": np.zeros((n, 38, 13)),
    }


def simulate(z, light):
    """Cambio global en log RGB aplicado al tejido y ambos testigos."""
    z["ref"][:, :, :3] = light
    z["ref"][:, :, 3:6] = light
    d = _chroma(light) - _chroma((z["ref"] @ _COEF).clip(-20, 20))
    z["g"] += d[:, :, 0:1]
    z["b"] += d[:, :, 1:2]


class Luz(unittest.TestCase):
    def test_entrada(self):
        for n in (0, 1, 3):
            x = extract(synthetic(n))
            self.assertEqual(x.shape, (n, 38, WIDTH))
            self.assertEqual(len(CHANNELS), WIDTH)
            self.assertEqual(x.dtype, np.float32)
            self.assertTrue(np.isfinite(x).all())

    def test_perfil_invalido(self):
        z = synthetic()
        z["valid"][0] = False
        z["g"][0] = 4.0
        np.testing.assert_array_equal(extract(z)[0], 0)
        z["b"][1, 3, 12] = np.nan
        with self.assertRaises(ValueError):
            extract(z)

    def test_deriva_compartida(self):
        z = synthetic()
        z["g"][:] = 10 * np.exp(-np.arange(38)[None, :, None] / 14)
        z["b"][:] = 0.6 * z["g"]
        expected = extract(z)
        light = np.linspace(0.0, 1.0, 38)[None, :, None] * np.array([2.0, 6.0, 8.0])
        simulate(z, light)
        idx = [*range(13), 16, 17, 18, 19]
        np.testing.assert_allclose(
            extract(z)[:, :, idx], expected[:, :, idx], atol=1e-6
        )

    def test_cambio_local(self):
        z = synthetic()
        z["g"][0, 20:, 4] = 1.0
        q = extract(z)
        self.assertTrue(np.all(q[0, 21:, 4] > 0))
        np.testing.assert_array_equal(
            q[0, :, [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12]], 0
        )
        np.testing.assert_array_equal(q[0, :, 13:16], q[1, :, 13:16])

    def test_sin_testigo(self):
        z = synthetic()
        z["confidence"][:, :, 3] = 0.0
        z["ref"][:, :, 1] = 4.0
        prior = _chroma((z["ref"] @ _COEF).clip(-20, 20))
        z["g"] -= prior[:, :, 0:1]
        z["b"] -= prior[:, :, 1:2]
        f = extract(z)
        np.testing.assert_allclose(f[:, :, 14:16], 0)
        np.testing.assert_allclose(f[:, :, :13], 0, atol=1e-6)

    def test_desacuerdo(self):
        z = synthetic()
        z["ref"][0, 20:, 1] = 3
        out = extract(z)
        self.assertGreater(out[0, 20, 14], 0)
        self.assertLess(out[0, 20, 18], out[0, 20, 19])
        self.assertLess(out[0, 20, 15], out[1, 20, 15])

    def test_no_usa_final_como_reposo(self):
        z = synthetic()
        z["g"][1, -3:, :] = 6
        out = extract(z)
        np.testing.assert_array_equal(out[0, :32], out[1, :32])
        self.assertGreater(out[1, -1, 0], 0)

    def test_paridad(self):
        rng = np.random.default_rng(378)
        z = synthetic(16)
        for k in ("b", "g", "ref"):
            z[k][...] = rng.normal(size=z[k].shape)
        a = extract(z)
        b = np.concatenate(
            [extract({k: v[i : i + 1] for k, v in z.items()}) for i in range(16)]
        )
        np.testing.assert_array_equal(a, b)


def study():
    from luz355 import representation, settings
    from perfiles366 import get

    rr, z = get("oldFactor")
    ids = {
        (r["seed"], r["family"], r["case"], r["motion"], r["crf"], r["light"]): i
        for i, r in enumerate(rr)
    }
    assert len(ids) == len(rr) == 384

    def matches(j, a, b):
        pairs = []
        for k, i in ids.items():
            if k[j] == a:
                t = ids[(*k[:j], b, *k[j + 1 :])]
                if j == 5:
                    assert rr[i]["raw"] == rr[t]["raw"]
                if z["valid"][i] and z["valid"][t]:
                    pairs.append((i, t))
        return np.array(pairs).T

    stable, down = matches(5, "estable", "descenso")
    event, stopped = matches(2, "llega", "detenida")
    print("Pares de luz", len(stable), "y de evento", len(event))
    print(
        "Cambios en origen detectado",
        int((z["start"][stable] != z["start"][down]).sum()),
    )
    for label, s in (
        ("349", z["shape"]),
        ("355", representation(z, settings())),
        ("378", extract(z)),
    ):
        tail = np.median(s[:, -3:, :13], 2).mean(1)
        err = tail[down] - tail[stable]
        gap = tail[stopped] - tail[event]
        print(
            label,
            "distancia y sesgo de luz",
            np.abs(err).mean(),
            err.mean(),
            "orden y mediana",
            int((gap > 0).sum()),
            np.median(gap),
        )


if __name__ == "__main__":
    if "--study" in sys.argv:
        study()
    else:
        unittest.main()
