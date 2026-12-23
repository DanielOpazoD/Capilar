"""Pruebas portables del testigo exterior de Capilar 392."""

import unittest

import numpy as np

from estudio392 import field
from referencia392 import _INVERSE, _RESPONSE, _chroma, extract, reference


def fixture(n=3):
    return {
        "valid": np.ones(n, bool),
        "g": np.zeros((n, 38, 13)),
        "b": np.zeros((n, 38, 13)),
        "ref": np.zeros((n, 38, 15)),
        "noise": np.zeros(n),
        "confidence": np.broadcast_to(
            np.array([1.0, 0.0, 0.0, 4.0]), (n, 38, 4)
        ).copy(),
    }


class Reference(unittest.TestCase):
    def test_shape_and_batch(self):
        rng = np.random.default_rng(392)
        z = fixture()
        for k in ("ref", "g", "b"):
            z[k] = rng.normal(size=z[k].shape)
        y = extract(z)
        self.assertEqual(y.shape, (3, 38, 16))
        self.assertEqual(y.dtype, np.float32)
        self.assertEqual(extract(fixture(0)).shape, (0, 38, 16))
        for i in range(len(y)):
            np.testing.assert_array_equal(
                y[i : i + 1], extract({k: v[i : i + 1] for k, v in z.items()})
            )

    def test_local_and_independent(self):
        z = fixture()
        z["g"][1, 10:, 4] = 4.0
        y = extract(z)
        np.testing.assert_array_equal(y[0], np.where(np.arange(16) == 4, 0.0, y[1]))
        np.testing.assert_allclose(y[1, 10:, 4], 4 * 0.74 / 25)

    def test_no_reference(self):
        z = fixture()
        z["g"][:] = 2.0
        z["confidence"][:, :, 3] = 0
        np.testing.assert_array_equal(extract(z), 0.0)

    def test_invalid(self):
        z = fixture()
        z["valid"][0] = False
        np.testing.assert_array_equal(extract(z)[0], 0.0)
        z["g"][1, 4, 2] = np.nan
        with self.assertRaises(ValueError):
            extract(z)

    def test_contaminated(self):
        z = fixture()
        z["ref"][0, :, 1:3] = -10
        z["ref"][1, :, 4:6] = -10
        z["ref"][2, :, 1:3] = -10
        z["ref"][2, :, 4:6] = -10
        _, trust, conflict = reference(z["ref"], z["confidence"])
        np.testing.assert_array_equal(trust[:2], 0.0)
        # El desacuerdo no delata una perturbación común.
        np.testing.assert_array_equal(conflict[2], 0.0)
        np.testing.assert_array_equal(trust[2], 1.0)

    def test_shaft_is_not_used_for_gain(self):
        z = fixture()
        z["ref"][:, :, 1:3] = 2.0
        z["ref"][1, :, 4:6] = 2.0
        gain, trust, _ = reference(z["ref"], z["confidence"])
        self.assertTrue(np.all(trust > 0))
        np.testing.assert_array_equal(gain[0], gain[1])

    def test_compensation(self):
        z = fixture()
        z["ref"][:, :, 1:3] = [2.0, 4.0]
        z["ref"][:, :, 4:6] = [2.0, 4.0]
        prior = _chroma(z["ref"] @ _INVERSE)
        gain = np.array([2.0, 4.0]) @ _RESPONSE.T
        z["g"][:] = gain - prior[..., 0:1]
        z["b"][:] = gain - prior[..., 1:2]
        np.testing.assert_allclose(extract(z)[:, :, :13], 0.0, atol=1e-6)

    def test_geometry(self):
        ref = np.zeros((1, 38, 4, 5))
        ref[..., 3] = 14.0
        ref[..., 1, 1:3] = [4.0, 6.0]
        center = np.full((1, 38, 2), [36.0, 20.0])
        gain, support = field(ref, center)
        self.assertTrue(support.all())
        np.testing.assert_allclose(gain[0, 1], np.array([4.0, 6.0]) @ _RESPONSE.T)
        ref[..., 1, 3] = 0.0
        self.assertFalse(field(ref, center)[1].any())


if __name__ == "__main__":
    unittest.main()
