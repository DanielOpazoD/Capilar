"""Controles de relojes locales. Tiempo en segundos desde el inicio de retirada."""

import json, unittest
from relojes469 import TIMES, predict


def build(times, stop=1.0):
    zones = []
    for i, t in enumerate(times):
        y = [max(1 - stop, 10 ** (-p / t)) for p in TIMES]
        zones.append(
            dict(
                id=i,
                xy=[50 + 5 * (i % 3), 50 + 5 * (i // 3)],
                weight=1 / len(times),
                strength=14,
                curve=[q / y[0] for q in y],
            )
        )
    return dict(zones=zones, times=list(TIMES))


class Relojes(unittest.TestCase):
    def test_clean(self):
        for t in (2.0, 4.0, 6.0, 7.0, 8.0):
            r = predict(build([t] * 9))
            self.assertLess(abs(t - r["time"]), 0.5)
            self.assertTrue(r["stable"])
            self.assertLessEqual(r["low"], r["time"])
            self.assertLessEqual(r["time"], r["high"])
            self.assertGreaterEqual(r["visible"], r["time"])
            self.assertEqual(r["crossed"], 9)
            self.assertEqual(r["spread"], 0)
            json.dumps(r, allow_nan=False)

    def test_partial(self):
        for top in (0.0, 0.85, 0.88, 0.89, 0.895):
            r = predict(build([7.0] * 9, top))
            self.assertIsNone(r["time"])
            self.assertGreater(r["end"], 0.10)
            self.assertFalse(r["stable"])
            self.assertGreater(r["quality"], 0.5)

    def test_end_not_visible(self):
        r = predict(build([9.3] * 9))
        self.assertIsNone(r["time"])

    def test_missing(self):
        for m in ({}, None, dict(zones=[]), dict(zones=[{}] * 3), dict(zones=[1])):
            self.assertIsNone(predict(m)["time"])
        for block in [(0,), (16, 17, 18), (11, 12, 13, 14)]:
            m = build([6] * 9)
            for z in m["zones"]:
                for j in block:
                    z["curve"][j] = None
            self.assertIsNone(predict(m)["time"])

    def test_spatial(self):
        m = build([6.0] * 7 + [2.0, 2.0])
        r = predict(m)
        self.assertAlmostEqual(r["time"], predict(build([6.0] * 9))["time"])
        self.assertGreater(r["spread"], 1.0)
        self.assertFalse(r["stable"])
        self.assertGreater(r["detail"][0]["time"], r["detail"][-1]["time"])
        self.assertEqual(r, predict(dict(surface=m, case="detenida", T=0)))
        self.assertEqual(r["time"], predict(dict(zones=m["zones"][::-1]))["time"])

    def test_flash_and_rebound(self):
        for gap in (1, 3):
            m = build([7.0] * 9, stop=0.89)
            for z in m["zones"]:
                z["curve"][4 : 4 + gap] = [0.0] * gap
            self.assertIsNone(predict(m)["time"])
        m = build([7.0] * 9)
        for z in m["zones"]:
            z["curve"][2:6] = [0.0] * 4
        self.assertIsNone(predict(m)["time"])

    def test_low_support(self):
        m = build([6] * 9)
        m["zones"][0]["weight"] = 20
        self.assertIsNone(predict(m)["time"])
        m = build([6] * 9)
        for z in m["zones"]:
            z["strength"] = 0.4
        self.assertIsNone(predict(m)["time"])
        self.assertIsNone(predict(build([7, 7]))["time"])

    def test_mixed(self):
        m = build([7.0] * 9)
        m["zones"][:5] = build([7] * 9, stop=0.89)["zones"][:5]
        self.assertIsNone(predict(m)["time"])
        self.assertLess(predict(m)["vote"], 0.5)

    def test_local_lighting(self):
        # Identidad observacional, control cuya alteración coincide en todas las celdas.
        visible = build([6.0] * 9)
        other = build([6.0] * 9, stop=0.89)
        for v, c in zip(visible["zones"], other["zones"], strict=True):
            c["curve"] = v["curve"].copy()
        self.assertEqual(predict(visible), predict(other))


if __name__ == "__main__":
    unittest.main()
