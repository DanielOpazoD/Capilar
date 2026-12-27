"""Pruebas del modelo de fin visual. No se requiere un banco descargado."""

import unittest

import numpy as np

from evaluar446 import metrics, report, score_session
from percepcion446 import GRID, predict, traces


def profile(t=5.0, amplitude=20.0, stop_at=1.0):
    x = np.zeros((1, 38, 124), dtype=float)
    residual = np.maximum(10 ** (-np.maximum(0, GRID - 1) / t), 1 - stop_at)
    x[0, :, 80:93] = amplitude * residual[:, None] / 25
    x[0, :, 31] = 0.6
    return x


class Perception(unittest.TestCase):
    def test_invalid(self):
        self.assertEqual([], predict(np.empty((0, 38, 124))))
        for a in [
            np.zeros((1, 38, 125)),
            np.zeros((38, 124)),
            np.full((1, 38, 124), np.nan),
            -np.ones((1, 38, 124)),
        ]:
            with self.assertRaises(ValueError):
                predict(a)

    def test_unusable(self):
        for x in [np.zeros((1, 38, 124)), profile(amplitude=0.2), profile(stop_at=0.4)]:
            self.assertEqual(0, predict(x)[0]["time"])

    def test_corona_support(self):
        x = profile()
        x[:, :, 80:85] = 0
        self.assertEqual(0, predict(x)[0]["time"])

    def test_clock(self):
        fast, slow = predict(np.concatenate([profile(2.0), profile(7.0)]))
        self.assertTrue(0 < fast["time"] < slow["time"] < GRID[-1])
        self.assertTrue(0 < slow["confidence"] <= 1)
        self.assertEqual(fast, predict(profile(2.0))[0])
        self.assertEqual(slow, predict(profile(7.0))[0])

    def test_perceptual_is_not_t90(self):
        partial = predict(profile(stop_at=0.87))[0]
        self.assertGreater(partial["time"], 0)

    def test_reversal(self):
        x = profile(2.0)
        x[:, 25:, 80:93] = 0.8
        self.assertEqual(0, predict(x)[0]["time"])

    def test_pause(self):
        x = profile(2.0)
        x[:, 19:24, 80:93] = 0.7
        self.assertGreater(predict(x)[0]["time"], GRID[23])

    def test_adapts(self):
        x = profile()
        before = predict(x)[0]["time"]
        x[0, :, 31] = 2
        self.assertLess(predict(x)[0]["time"], before)
        x[0, 9:21, 95] = 5
        self.assertGreater(predict(x)[0]["time"], before)

    def test_spatial_and_speed(self):
        x = profile()
        data = traces(x)
        x[0, 12:20, 80:85] += 0.4
        self.assertGreater(traces(x)["spatial"][0, 15], data["spatial"][0, 15])
        self.assertGreater(traces(x)["rate"][0, 19], data["rate"][0, 19])
        self.assertGreater(predict(x)[0]["time"], predict(profile())[0]["time"])

    def test_excludes_clock_and_predictions(self):
        x = profile()
        t = predict(x)
        x[:, :, :31] = 999
        x[:, :, 32:56] = 999
        x[:, :, 96:] = 999
        self.assertEqual(t, predict(x))

    def test_session_marks_and_repeat(self):
        a = {
            "grupo": "principal",
            "id_sintetico": "a",
            "metodo": "visible",
            "toma": "1",
            "caso": "llega",
            "par": "p",
            "retirada_s": "3",
            "estimacion_s": "3,9",
            "fin_menos_retirada_s": "4,2",
            "respuesta": "cifra",
        }
        r = {
            "case": "llega",
            "pair": "p",
            "start": 3.0,
            "m": {"start": 3.2},
            "T": 5.0,
            "neighbor": False,
        }
        predictions = {"a": (r, {"time": 4.0})}
        rows = [
            a,
            dict(a, grupo="repetición", toma="2", respuesta="duda", estimacion_s=""),
        ]
        result = score_session(rows, predictions)["groups"]
        self.assertEqual(result["principal"]["n"], 1)
        self.assertEqual(result["repetición"]["reported_vs_visual"]["n"], 0)
        self.assertAlmostEqual(result["principal"]["stop_vs_visual_common"]["mae"], 0)
        self.assertAlmostEqual(result["principal"]["reported_vs_visual"]["mae"], 0.1)
        with self.assertRaises(ValueError):
            score_session([a, a], predictions)

    def test_metrics(self):
        s = metrics([(0, 2), (2.5, 2), (2.499, 2)])
        self.assertEqual(
            [s[k] for k in ["n", "compared", "abstained", "within_half_second"]],
            [3, 2, 1, 1],
        )
        r = {"pair": "abc", "case": "detenida", "seed": 1, "T": None, "start": 3.0}
        a = dict(r, neighbor=False), {"reason": "abstención", "time": 0}
        b = dict(r, neighbor=True), {"reason": "fin visual", "time": 4.0}
        v = report([a, b])
        self.assertEqual(v["paired"]["added"], 1)
        self.assertEqual(v["primary"]["controls"]["detenida"]["apparent_end"], 0)
        self.assertEqual(v["challenge"]["controls"]["detenida"]["apparent_end"], 1)
        with self.assertRaises(ValueError):
            report([a, a])


if __name__ == "__main__":
    unittest.main()
