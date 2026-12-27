"""Pruebas del estimador físico. No abre referencias de examen."""

import unittest

import numpy as np

from ajuste586 import fit


def bank(n=768, seed=5861900, stress=False):
    rng = np.random.default_rng(seed)
    t = np.arange(101)[None, :] / 10
    duration = rng.uniform(0.9, 7.99, (n, 1))
    shape = rng.uniform(0.67, 1.95, (n, 1))
    scale = rng.uniform(0.018, 0.08, (n, 1, 1)) * rng.uniform(0.89, 1.11, (n, 1, 3))
    y = 10 ** (-((t / duration) ** shape))
    late = 10 ** (-((t / rng.uniform(8.02, 10.5, (n, 1))) ** shape))
    floor = np.maximum(y, rng.uniform(0.1002, 0.124, (n, 1)))
    if stress:
        y = 0.55 * y + 0.45 * 10 ** (
            -((t / duration) ** rng.uniform(0.59, 1.93, (n, 1)))
        )
    deviation = rng.uniform(0.0004, 0.004, (n, 1, 3))
    deviation[:, :, 0] *= 0.35
    x = np.ones((n, len(t[0]), 12))
    noise = deviation * rng.normal(size=(n, 101, 3))
    if stress:
        noise += rng.uniform(-0.002, 0.002, (n, 1, 3)) * np.cos(
            rng.uniform(1.0, 3.0, (n, 1, 3)) * t[:, :, None]
        )
    x[:, :, 3:6] = rng.normal(size=(n, 101, 3)) * deviation * 0.6
    x[:, :, 6:9] = deviation

    def make(a, b, c):
        q = x.copy()
        q[:, :, :3] = np.stack([a, b, c], 2) * scale + noise
        return q

    zero = np.zeros_like(y)
    return duration[:, 0], {
        "llega": make(y, y, y),
        "detenida": make(floor, floor, floor),
        "aditiva": make(y, zero, zero),
        "mixta": make(y, floor, floor),
        "oculta": make(y, y, floor),
        "pendiente": make(late, late, late),
        "comun": make(y, y, y),
    }


class Pruebas(unittest.TestCase):
    def test_fecha(self):
        t = np.arange(101) * 0.1
        for p in [0.65, 1.0, 1.9]:
            d = np.array([1.0, 3.0, 6.0, 7.55, 7.95, 8.1, 10.4])
            f = 10 ** (-((t[None, :] / d[:, None]) ** p))
            x = np.zeros((len(d), 101, 12))
            x[:, :, 9:] = 1.0
            x[:, :, :3] = 0.04 * f[:, :, None]
            r = fit(x)
            np.testing.assert_allclose(r["t"], d, atol=0.002)
            self.assertTrue(r["ok"][:4].all())
            self.assertFalse(r["ok"][-2:].any())
            self.assertTrue((r["sigma"] >= 0).all())

    def test_huecos(self):
        _, data = bank(10)
        x = data["llega"].copy()
        x[0, 2, 0] = np.nan
        x[1, 3, 9] = 0
        x[2, 88, 11] = np.inf
        x[3, 100, 3] = np.nan
        x[4, 45, 6] = -1
        r = fit(x)
        self.assertFalse(r["ok"][:5].any())
        self.assertTrue(np.isnan(r["t"][:5]).all())
        self.assertEqual(len(fit(x[:0])["ok"]), 0)
        with self.assertRaises(ValueError):
            fit(x[:, :81])

    def test_control(self):
        _, data = bank(48)
        for name in ["aditiva", "detenida", "pendiente", "mixta"]:
            self.assertFalse(fit(data[name])["ok"].any())

    def test_doble_sombra(self):
        t = np.arange(101) * 0.1
        f = 10 ** (-((t / 4.0) ** 1.4))
        x = np.zeros((1, 101, 12))
        x[:, :, 9:] = 1.0
        x[:, :, :3] = f[:, None] * np.array([0.060, 0.042, 0.043])
        r = fit(x)
        np.testing.assert_allclose(r["t"], 4.0, atol=0.002)
        self.assertFalse(r["ok"].any())

    def test_igualdad(self):
        _, data = bank(42)
        a = fit(data["llega"])
        b = fit(data["comun"])
        c = fit(data["llega"][2:3])
        for field in a:
            np.testing.assert_equal(a[field], b[field])
            np.testing.assert_allclose(c[field], a[field][2:3], atol=1e-10)


def compare():
    for stress in [False, True]:
        d, sets = bank(stress=stress)
        for name, v in sets.items():
            r = fit(v)
            # Los comparadores usan solo sus propias estimaciones.
            early = r["t0"]
            raw = r["crossing"]
            admitted = r["ok"]
            valid0 = (early > 0) & (early <= 8)
            valid1 = (raw > 0) & (raw <= 8)
            row = [str(stress), name]
            for clock, valid in ((early, valid0), (raw, valid1), (r["t"], admitted)):
                row.append(str(valid.sum()))
                if name == "llega":
                    row.extend(
                        [
                            str((valid & (abs(clock - d) < 0.5)).sum()),
                            f"{abs(clock - d)[valid].mean():.3f}",
                        ]
                    )
            print(*row, flush=True)


if __name__ == "__main__":
    compare()
