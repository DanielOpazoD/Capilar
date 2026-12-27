import numpy as np
from unittest import TestCase, main
from verde240 import optical, crossing, TIME, W, MASK
from meseta243 import endpoint
from regla244 import combine
from lector244 import show
from metricas245 import summary


class Checks(TestCase):
    def setUp(self):
        self.r = np.ones((2, 39, 150, 4), "f")
        self.r[:, :, :, :3] = 110
        self.r[:, 1:, :127, 1] *= np.exp(0.17 * (10 ** (-TIME / 3)))[None, :, None]
        self.t = np.array([3.0, 3.0])

    def test_area(self):
        np.testing.assert_allclose(W.sum(0), 1)
        np.testing.assert_allclose(MASK.sum(1), 1)
        self.assertEqual(W.shape, (127, 25))

    def test_red(self):
        f = optical(self.r, self.t)
        self.r[..., 0] = 255
        np.testing.assert_array_equal(
            f["features"], optical(self.r, self.t)["features"]
        )

    def test_clip(self):
        self.r[:, 20:25, :127, 1] = 255
        o = optical(self.r, self.t)
        self.assertFalse(o["ok"].any() or o["available"].any() or o["tailok"].any())

    def test_blind(self):
        self.r[..., 3] = 0
        self.assertFalse(optical(self.r, self.t)["ok"].any())

    def test_common(self):
        ref = optical(self.r, self.t, True)["views"]
        self.r[:, 1:, :, 1] *= np.linspace(1, 1.15, 38)[None, :, None]
        moved = optical(self.r, self.t, True)["views"]
        np.testing.assert_allclose(moved[:, :, 1:5], ref[:, :, 1:5], atol=1.0e-6)
        self.assertGreater(np.max(abs(moved[:, :, 0] - ref[:, :, 0])), 0.1)

    def test_stop(self):
        self.r[:, 1:, :127, 1] = (
            110 * np.exp(0.17 * np.maximum(0.104, 10 ** (-TIME / 3)))[None, :, None]
        )
        a = optical(self.r, self.t)
        self.assertTrue(a["tailok"].all())
        self.assertFalse(a["ok"].any())

    def test_persistence(self):
        v = np.ones((2, 38, 1))
        v[0, 17] = 0
        v[1, 17:19] = 0
        time, ok = crossing(v, 0.1)
        self.assertFalse(ok[0, 0])
        self.assertTrue(ok[1, 0])
        self.assertAlmostEqual(time[1, 0], TIME[17] - 0.025)

    def test_independence(self):
        self.r[1] *= 0.95
        x = optical(self.r, self.t)
        for j in (0, 1):
            for k, v in optical(self.r[j : j + 1], self.t[j : j + 1]).items():
                np.testing.assert_allclose(v, x[k][j : j + 1], atol=1e-6)

    def test_endpoint(self):
        t = np.array([4.0, np.inf, 7.0, 6.0])
        y = np.zeros((4, 40))
        y[2, -1] = 0.08
        y[3, -3] = 0.021
        np.testing.assert_array_equal(endpoint(t, y), [True, False, False, False])

    def test_display(self):
        self.assertEqual(show({"244": dict(t90=8.1)}), "≥8 s")
        self.assertIn("Sin cifra", show({"244": None, "via": "pausa"}))

    def test_missing(self):
        self.r[0, 5, 2, 0] = np.nan
        with self.assertRaises(ValueError):
            optical(self.r, self.t)

    def test_early(self):
        r = dict(key="a", start=1.0, T=8.0, v=dict(onset=1.0, at=8.99, t90=8.0))
        b = summary([r, r | dict(key="b", T=None), r | dict(key="c", v=None)], "v")
        self.assertEqual((b["positive"], b["valid"], b["fp"]), (2, 0, 2))

    def test_previously_rejected(self):
        y = np.ones(2)
        f = dict(
            available=y > 0,
            prior=y * 6,
            lower=y,
            vote=y * 4,
            agree=y,
            sensitive=y * 0.01,
            hit=y * 0.97,
            near=y * 0.01,
            tail=y * 0.03,
            low=y * 0.98,
            ready=y * 0.95,
            med=y,
            base=y,
            width=y * 0.05,
        )
        prior = dict(
            choose=y < 0,
            admitted=np.array([True, False]),
            clock=y,
            tests=np.ones((2, 11)) * 6,
        )
        prior["tests"][:, 10] = 0.10
        out = combine(
            f,
            np.ones((2, 7)) * 6,
            prior,
            dict(thresholds=[2.0, 1.0, 2.0], rescue=0.0, shift=1),
        )
        np.testing.assert_array_equal(out[0], [False, True])


if __name__ == "__main__":
    main()
