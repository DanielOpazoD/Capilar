"""Controlar el horizonte causal y evitar etiquetar cambios de un solo cuadro como persistentes."""

import io
import unittest

import numpy as np

import compresion269 as c
import visibilidad269 as v


class Compression(unittest.TestCase):
    def test_raw_comparison_counts_changed_pixels_once(self):
        a = io.BytesIO(bytes(18))
        b = io.BytesIO(bytes(6) + bytes([1, 1, 1, 0, 0, 0]) + bytes(6))
        self.assertEqual(c.raw_compare(a, b, 6, 3, 1), (1, 1))

    def test_a_changed_past_frame_is_not_equal_history(self):
        a = io.BytesIO(bytes(18))
        b = io.BytesIO(bytes([1]) + bytes(17))
        self.assertEqual(c.raw_compare(a, b, 6, 3, 2), (0, 0))

    def test_equal_until_end(self):
        self.assertEqual(
            c.raw_compare(io.BytesIO(bytes(12)), io.BytesIO(bytes(12)), 6, 2, 1), (2, 0)
        )

    def test_truncated_replay_fails(self):
        with self.assertRaises(AssertionError):
            c.raw_compare(io.BytesIO(bytes(5)), io.BytesIO(bytes(6)), 6, 1, 0)

    def test_horizon_includes_the_frame_at_t90(self):
        for t, expected in [
            ("", "empty"),
            ("6", "visible"),
            ("5.999", "visible"),
            ("6.0001", "absent"),
        ]:
            self.assertEqual(
                v.selected({"pixelSeconds": t, "t90": "6"}), expected != "visible"
            )

    def test_crf_contrasts_are_paired(self):
        template = {
            "seed": 1,
            "firstDecoded": 9,
            "frames": 10,
            "t90Frame": 5,
            "firstRGB": 1,
            "differentPixelsAtT90": 2,
        }
        rows = [
            dict(template, crf14=a, crf27=b)
            for a, b in [(5, 3), (4, 7), (8, 5), (8, 7)]
        ]
        q = v.summary(rows)
        self.assertEqual(
            (q["hands"], q["pairs"], q["only14"], q["only27"]), (1, 4, 1, 1)
        )


class LateArtifact(unittest.TestCase):
    def test_two_complete_closes_and_censoring(self):
        t = np.array([5.0, 5.25, 5.50, 5.75])
        m = v.valid_closes(t, 5.0, 5.50)
        np.testing.assert_array_equal(m, [False, True, True, False])
        self.assertTrue(v.event(m, -np.ones(4)))
        self.assertIsNone(v.event(v.valid_closes(t, 5.001, 5.5), np.ones(4)))

    def test_sign_and_magnitude(self):
        m = np.array([True, True])
        d = np.array([-0.3, -0.5])
        self.assertEqual(v.event(m, d, d), [True, True])
        self.assertEqual(v.event(m, d, d * 2), [True, False])
        self.assertEqual(v.event(m, d, -d), [False, False])
        self.assertEqual(v.event(m, d, np.array([-0.1, -0.4])), [False, False])
        self.assertFalse(v.event(m, np.array([0.5, -0.5])))

    def test_no_window_after_horizon(self):
        m = v.valid_closes(np.array([9.75, 10, 10.25]), 9.5, 10.5)
        np.testing.assert_array_equal(m, [True, True, False])


if __name__ == "__main__":
    unittest.main()
