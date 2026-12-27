"""Pruebas sintéticas de escala local, enmascaramiento y evidencia directa."""

import json
import unittest

import numpy as np

from oculto482 import TIMES, _parse, predict, reconstruct


def mesh(t=8.3, deficit=0.0):
    d = np.maximum(10.0 ** (-TIMES / t), deficit)
    return dict(
        times=TIMES.tolist(),
        zones=[
            dict(
                id=i,
                xy=[i % 4 * 5, i // 4 * 5],
                strength=(10 + i) * d[0],
                curve=(d / d[0]).tolist(),
            )
            for i in range(16)
        ],
    )


def delayed(s):
    for k, zone in enumerate(s["zones"][:3], 1):
        zone["curve"][:k] = [None] * k
    return s


class Tests(unittest.TestCase):
    def test_delayed_scale(self):
        s = mesh()
        x, _, _ = _parse(s, None)
        a = reconstruct(*_parse(delayed(s), None))
        self.assertEqual(a["late"].sum(), 3)
        self.assertEqual(a["fill"].sum(), 6)
        np.testing.assert_allclose(a["y"] * a["a"][:, None], x[:16], atol=1e-10)
        # La amplitud de las celdas tardías se infiere de lo que sí quedó visible.
        s["zones"][1]["strength"] *= 2
        s["zones"][1]["curve"] = [
            None if c is None else c / 2 for c in s["zones"][1]["curve"]
        ]
        b = reconstruct(*_parse(s, None))
        np.testing.assert_allclose(a["a"], b["a"])

    def test_no_anchor(self):
        for n in (0, 1, 2):
            s = mesh()
            for z in s["zones"][n:]:
                z["curve"][0] = None
            self.assertIsNone(predict(s)["time"])

    def test_no_neighbors(self):
        s = mesh()
        s["zones"][0]["xy"] = [100, 100]
        s["zones"][0]["curve"][0] = None
        a = reconstruct(*_parse(s, None))
        self.assertFalse(a["keep"][0])
        self.assertFalse(a["fill"][0].any())

    def test_end_missing(self):
        s = mesh()
        for z in s["zones"][:10]:
            z["curve"][-1] = None
        p = predict(s)
        self.assertGreater(p["filled"], 0)
        self.assertIsNotNone(p["restored"][-1])
        self.assertIsNone(p["observed"][-1])
        self.assertIsNone(p["time"])

    def test_end_all_hidden(self):
        s = mesh()
        for z in s["zones"]:
            z["curve"][-2:] = [None, None]
        p = predict(s)
        self.assertEqual(p["restored"][-2:], [None, None])
        self.assertIsNone(p["time"])

    def test_direct_unchanged(self):
        s = delayed(mesh())
        a = predict(s)
        b = predict(dict(s, zones=s["zones"][3:]))
        self.assertEqual(a["observed"], b["observed"])
        self.assertEqual(a["directForecast"], b["directForecast"])
        self.assertEqual(a["firstVisible"], [13, 1, 1, 1])
        self.assertEqual(a["recovered"], 3)

    def test_stopped(self):
        for t in (2.5, 5.0, 7.6, 8.3):
            for d in (0.105, 0.11):
                p = predict(delayed(mesh(t, d)))
                self.assertIsNotNone(p["forecast"])
                self.assertIsNone(p["time"])
                json.dumps(p, allow_nan=False)

    def test_side(self):
        for t in (7.6, 8.3):
            p = predict(delayed(mesh(t)))
            self.assertAlmostEqual(p["time"], t, delta=0.3)
            self.assertEqual(p["late"] >= 0.5, t >= 8)
            self.assertTrue(p["advancing"])
            json.dumps(p, allow_nan=False)

    def test_flat_geometry(self):
        s = mesh()
        for z in s["zones"]:
            z["strength"] = 12.0
        self.assertIsNone(predict(s)["time"])

    def test_invalid(self):
        s = mesh()
        for data in (
            None,
            {},
            dict(s, times=[0.5]),
            dict(s, zones=[s["zones"][0]] * 8),
            dict(s, zones=None),
        ):
            self.assertIsNone(predict(data)["time"])

    def test_no_labels(self):
        s = mesh()
        self.assertEqual(
            predict(s), predict(dict(s, case="nula", T=3, limit=0.89, seed=1998))
        )


if __name__ == "__main__":
    unittest.main()
