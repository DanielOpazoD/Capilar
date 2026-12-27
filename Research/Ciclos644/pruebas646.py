"""Pruebas del selector. La integración opcional usa únicamente cachés de ajuste."""

import unittest
from pathlib import Path

import numpy as np

import alternativa646 as alt


def decision_inputs(n):
    a, f, g, h, d = [
        {k: np.full(n, 0.01) for k in spec.split()} for spec in alt.FIELDS
    ]
    for obj, flag in zip((a, f, g, h, d), ("v", "ok", "ok", "ok", "valid"), strict=True):
        obj[flag] = np.ones(n, dtype=bool)
    a["clock"] = np.full(n, 4.0)
    for obj in f, g, h, d:
        obj["t"] = np.full(n, 4.0)
    h["minTime"][:] = 3.9
    h["maxTime"][:] = 4.1
    h["worst"][:] = 4
    d["mixed"][:] = -5
    d["score"][:] = 4
    d["vote"][:] = 4
    return a, f, g, h, d, np.full(n, np.nan), np.full(n, np.nan)


class AlternativeTests(unittest.TestCase):
    def test_thresholds_and_earlier_veto(self):
        a, f, g, h, d, old, now = decision_inputs(7)
        old[4] = 4
        now[5] = 4
        h["peak"][6] = 0.10
        confidence = np.array([4.35, 4.36, 4.65, 4.66, 6, 6, 6])
        _, broad, strict = alt.select(f, g, h, d, old, now, a["v"], confidence)
        np.testing.assert_array_equal(broad, [0, 1, 1, 1, 0, 0, 1])
        np.testing.assert_array_equal(strict, [0, 0, 0, 1, 0, 0, 0])

    def test_quality_and_range(self):
        args = decision_inputs(10)
        a, f, g, h, d, old, now = args
        a["v"][0] = f["ok"][1] = g["ok"][2] = h["ok"][3] = False
        d["valid"][4] = False
        a["clock"][5] = np.nan
        h["tail"][6] = np.inf
        d["t"][7:10] = (0, 8.001, 8)
        ans = alt.from_decisions(*args)
        for key in ("estricta", "amplia"):
            self.assertFalse(ans[key][:9].any())
            self.assertEqual(ans[key].dtype, np.dtype(bool))
        self.assertTrue(np.isnan(ans["t"][:9]).all())
        self.assertEqual(ans["t"][9], 8.0)

    def test_no_labels_or_other_rows(self):
        args = decision_inputs(3)
        before = alt.from_decisions(*args)
        for d in args[:5]:
            d.update(origen=np.array(["A", "B", "B"]), verdad=np.arange(3))
        args[0]["motion"][1:] = -1
        args[2]["t"][1:] = 7.1
        after = alt.from_decisions(*args)
        self.assertEqual(alt.design(*args[:5]).shape, (3, 140))
        self.assertEqual(len(alt.parameters()), 6)
        self.assertTrue(np.isfinite(before["confianza"]).all())
        for key in before:
            np.testing.assert_allclose(after[key][0], before[key][0], atol=1e-9)

    def test_invalid_shapes(self):
        x = decision_inputs(2)
        x[2]["ok"] = np.ones(1, dtype=bool)
        with self.assertRaises(ValueError):
            alt.from_decisions(*x)
        y = decision_inputs(2)
        y[1]["t"] = np.ones((2, 1))
        with self.assertRaises(ValueError):
            alt.from_decisions(*y)

    def test_historical_integration(self):
        work = Path(__file__).resolve().parents[2] / "build/ciclos637"
        data = []
        for suffix in ("ref625", "625", "631", "638"):
            path = work / f"e642base_{suffix}.npz"
            if not path.is_file():
                self.skipTest("Cachés históricas no instaladas")
            with np.load(path, allow_pickle=False) as f:
                data.append({k: y[:1024] for k, y in f.items()})
        out = alt.scores(*data)
        self.assertTrue(out["estricta"].any())
        self.assertFalse((out["estricta"] & ~out["amplia"]).any())
        j = np.flatnonzero(out["estricta"])[0]
        single = alt.scores(*[{k: v[[j]] for k, v in x.items()} for x in data])
        for key in out:
            np.testing.assert_allclose(out[key][[j]], single[key], atol=1e-6)


if __name__ == "__main__":
    unittest.main()
