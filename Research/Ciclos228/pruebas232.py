"""Contratos del lector y de los indicadores de investigación."""

import unittest
import numpy as np
import bosque231
from regla232 import date, policy, rescue
from lector232 import display
from metricas233 import compare, summary
from senal231 import traces
from anatomia228 import choose


class Tests(unittest.TestCase):
    def test_common(self):
        rng = np.random.default_rng(231)
        v = rng.normal(size=(4, 38, 92))
        x = v.copy()
        x[:, :, :66] += rng.normal(size=(4, 38, 1))
        for a, b in zip(traces(v, 0.305), traces(x, 0.305)):
            np.testing.assert_allclose(a, b, atol=1e-12)

    def test_nodes(self):
        r = np.random.default_rng(232)
        x = r.normal(size=(320, 20))
        y = r.normal(size=320)
        clf = bosque231.train(x, y, np.zeros_like(y), y < 3, y < 0)
        np.testing.assert_allclose(
            clf.predict(x), bosque231.apply(x, bosque231.export(clf)), atol=1e-10
        )

    def test_date(self):
        _, _, r = policy()
        flags = np.array([True, True, False, False])
        a = dict(
            t2=np.full(4, 4.0),
            h=np.array([True, False, True, False]),
            c=flags,
            date=np.ones(4) * 3,
            med=np.array([8.0, 2.0, 8.0, 1.0]),
        )
        np.testing.assert_allclose(date(a, np.zeros((4, 9)), r), [3, 4, 4.18, 3.82])

    def test_disagreement(self):
        a = {
            k: np.ones(3) * v
            for k, v in dict(
                confidence=5, odds=5, near=0, precision=1, mass=1, spread=0
            ).items()
        }
        u = np.ones((3, 9)) * 6
        u[:, 8] = 0.1
        u[1, 0] = 0
        a["spread"][2] = 1
        self.assertEqual(rescue(a, u, policy()[-1]).tolist(), [True, False, False])

    def test_no_landmarks(self):
        self.assertIsNone(choose(dict(old=True)))

    def test_cap(self):
        for v in [8, 8.01, 9.9]:
            self.assertEqual(display({"232": dict(t90=v)}, "232"), "≥8 s")
        self.assertIn("Sin cifra", display({}, "232"))

    def test_early(self):
        row = {"start": 4, "T": 5, "232": dict(t90=5, at=8.99, onset=3)}
        self.assertTrue(compare(row, "232")[1])
        row["232"]["at"] = 9
        self.assertFalse(compare(row, "232")[1])
        row["T"] = None
        self.assertTrue(compare(row, "232")[1])

    def test_missing(self):
        data = [
            {
                "key": i,
                "start": 0,
                "T": 4,
                "232": None if t is None else dict(t90=t, at=8, onset=0),
            }
            for i, t in enumerate([None, 4.5, 4.49, 5])
        ]
        z = summary(data, "232")
        self.assertEqual([z["hit"], z["large"], z["coverage"]], [1, 1, 0.75])


if __name__ == "__main__":
    unittest.main()
