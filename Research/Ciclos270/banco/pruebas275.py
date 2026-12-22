"""Verificar que cada par queda en una sola etapa y que los plazos se respetan."""

import unittest

from etapas275 import CENSOR, CUTS, STAGES, classify, frame_limit, summarize


class Visibility(unittest.TestCase):
    def setUp(self):
        self.row = {
            "start": "3.0",
            "t90": "7.0",
            "pixelFrame": "303",
            "forkFrame": "298",
            "status": "ok",
            "positiveOnset": "3.0",
            "featuresSeconds": "7.375",
            "persistent01Seconds": "7.625",
        }
        self.replay = {"firstRGB": "299", "firstDecoded": "303"}

    def stage(self, delay=0):
        return classify(self.row, self.replay, delay)

    def test_different_representations(self):
        self.assertEqual(
            [self.stage(t) for t in CUTS],
            ["codec", "features", "transient", "persistent"],
        )

    def test_same_sampled_curve_at_crossing(self):
        self.row["forkFrame"] = "301"
        self.replay["firstRGB"] = "301"
        self.assertEqual(self.stage(), "latent")
        self.row["forkFrame"] = "300"
        self.assertEqual(self.stage(), "rgb")
        self.replay["firstRGB"] = "300"
        self.assertEqual(self.stage(), "codec")

    def test_boundary_frame_is_included(self):
        self.row["pixelFrame"] = "300"
        self.assertEqual(classify(self.row, None, 0), "features")
        self.assertEqual(frame_limit(3, 6.999999), 299)
        self.assertEqual(frame_limit(3, 7.0), 300)

    def test_no_pixel_change_after_ten_seconds(self):
        self.row.update(pixelFrame="", t90="9.0")
        self.replay["firstDecoded"] = "391"
        self.assertEqual(self.stage(1), "codec")
        self.assertEqual(self.stage(1.01), CENSOR)

    def test_missing_profiles_and_incomplete_windows(self):
        self.row.update(status="sin perfil", positiveOnset="")
        self.assertEqual(self.stage(0.25), "unavailable")
        self.row.update(status="ok", t90="9", positiveOnset="3")
        self.assertEqual(self.stage(1), "unavailable")

    def test_do_not_guess_rgb_without_replay(self):
        with self.assertRaises(AssertionError):
            classify(self.row, None, 0)

    def test_brief_change_is_not_sustained(self):
        self.row.update(persistent01Seconds="")
        self.assertEqual(self.stage(1), "transient")

    def test_preserve_hand_and_case_denominators(self):
        q = summarize(
            [
                {"seed": seed, "at": dict.fromkeys(CUTS, label)}
                for seed, label in ((1, "features"), (1, "persistent"), (2, CENSOR))
            ]
        )
        self.assertEqual((q["pairs"], q["hands"]), (3, 2))
        for counts in q["at"].values():
            self.assertEqual(sum(counts[k] for k in STAGES), 2)
            self.assertEqual(counts[CENSOR], 1)


if __name__ == "__main__":
    unittest.main()
