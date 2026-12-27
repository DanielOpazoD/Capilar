"""Controles del diagnóstico de regiones con matrices artificiales."""

import unittest

import numpy as np

from referencias233 import compare, consecutive, summary
from verificar_previos import validate_inputs


class Tests(unittest.TestCase):
    def test_bad_input(self):
        z = np.full((2, 39), 1 / 39.0)
        x = {"posterior": z, "familyGap": np.array([0.0, 0.0])}
        validate_inputs(x)
        x["familyGap"][1] = np.inf
        with self.assertRaises(AssertionError):
            validate_inputs(x)
        x["familyGap"][1] = 0.0
        z[0, 1] = 0.0
        with self.assertRaises(AssertionError):
            validate_inputs(x)
        z[0, 1] = -0.01
        z[0, 2] += 1 / 39.0 + 0.01
        with self.assertRaises(AssertionError):
            validate_inputs(x)

    def test_changes(self):
        self.assertEqual(consecutive(np.array([2.0, -2.0, 1.0])), 0.0)
        self.assertEqual(consecutive(np.array([0.0, 4.0, 0.0])), 0.0)
        self.assertEqual(consecutive(np.array([0.0, -2.0, -1.5])), 1.5)
        self.assertEqual(consecutive(np.array([])), 0.0)

    def test_region(self):
        a = np.zeros((39, 150, 4))
        b = a.copy()
        b[0, :127, :3] = 3
        b[1:3, 127:135, 1] = 2
        b[1:, 135:150, :3] = 4
        b[1:, 0, 3] = 7
        x = compare(a, b, 0.875, 0.625)
        self.assertTrue(x["tissue127"]["restDifferent"])
        self.assertFalse(x["tissue127"]["anyRGB"])
        self.assertTrue(x["ring8"]["beforePixels"])
        self.assertTrue(x["shaft15"]["anyRGB"])
        self.assertEqual(x["ring8"]["sustained"], 2.0)
        self.assertEqual(x["shaft15"]["sustained"], 0.0)
        self.assertEqual(summary([x])["paired"]["1.0"]["ringOnly"], 1)
        self.assertEqual(compare(a, b, 0.874)["ring8"]["sustained"], 0)

    def test_boundary(self):
        a = np.zeros((39, 150, 4))
        b = a.copy()
        b[1:, 135:150, 0] = 1
        x = summary([compare(a, b, 10)])
        self.assertEqual(x["shaft15"]["above"], {"0.1": 1, "1.0": 0})
        self.assertEqual(x["paired"]["0.1"]["shaftOnly"], 1)
        self.assertEqual(x["externalRGB"], 1)


if __name__ == "__main__":
    unittest.main()
