"""Pruebas del laboratorio y, si ya se generaron, de los resultados pareados."""

import json
import unittest

import numpy as np
from proteccion63 import check

from anatomia64 import THRESHOLD, TOL, find
from banco64 import IDS, make_cases
from bandas64 import HERE
from pliegues64 import arms, scene
from reunir64 import SETS
from seguimiento64 import track
from trama64 import weave


class Fidelity(unittest.TestCase):
    def test_empty_strip(self):
        line = np.full((120, 48, 3), 133, np.uint8)
        self.assertLess(find(line)[1], THRESHOLD)
        self.assertIsNone(track(line, line, 1.50))

    def test_arc(self):
        y, x = np.indices((120, 48))
        a = 1.42 + 0.19 * ((x + 0.5) / 48 - 0.5) + 0.2 * ((x + 0.5) / 48 - 0.5) ** 2
        g = 152 - 36 * np.exp(-((((y + 0.5) / 48 - a) / 0.03) ** 2))
        loc, score = find(np.stack([g] * 3, axis=2).astype("u1"))
        self.assertLess(abs(loc - 1.42), 0.04)
        self.assertGreater(score, THRESHOLD)

    def test_operator_edge(self):
        a = np.full((120, 48, 3), 128, "u1")
        a[48:51] = 60
        a[72:75] = 110
        loc, score = find(a)
        self.assertGreater(score, THRESHOLD)
        self.assertGreater(abs(loc - 1.52), TOL)

    def test_translation_and_occlusion(self):
        a = np.random.default_rng(141).integers(64, 156, (120, 48, 3), dtype="u1")
        b = np.roll(a, (4, -1), axis=(0, 1))
        b[:54] = 110
        self.assertAlmostEqual(track(a, b, 1.51), 4 / 48, delta=0.01)

    def test_material(self):
        x = np.arange(-3, 4, dtype="f")
        v = weave(x, 2 * x, 211, 0)
        self.assertTrue(np.allclose(weave(x, 2 * x, 211, 0), v))
        self.assertFalse(np.allclose(weave(x, 2 * x, 212, 0), v))
        self.assertTrue(np.all((v >= 0.75) & (v <= 1.25)))

    def test_geometry(self):
        cfg, h = scene("usual", 2001002, "original")
        for arm in ("liso", "variable", "textura"):
            cfg2, h2 = scene("usual", 2001002, arm)
            self.assertEqual(cfg, cfg2)
            np.testing.assert_array_equal(h.owner, h2.owner)
            np.testing.assert_array_equal(h.depth, h2.depth)
            self.assertGreater(np.max(np.abs(h.rest - h2.rest)), 1.0e-4)

    def test_design(self):
        self.assertFalse(set(IDS["ensayo64"]) & set(IDS["trama64"]))
        self.assertEqual(IDS["fino64"], IDS["ensayo64"])
        for n in SETS:
            self.assertEqual(len(IDS[n]), 80)
            for i in IDS[n]:
                a, b, c, d = make_cases(i)
                self.assertLess(a[1], 4.0)
                self.assertTrue(6.0 <= b[1] < 10.0)
                self.assertIsNone(c[1])
                self.assertIsNone(d[1])
        self.assertTrue(check())

    @unittest.skipUnless((HERE / "Resultados.json").is_file(), "Sin resultados todavía")
    def test_summary(self):
        records = json.loads((HERE / "Resultados.json").read_text())
        self.assertEqual(records["overall"]["mp4"], 2880)
        self.assertEqual(records["overall"]["hands"], 160)
        both = records["interaction"]
        self.assertLessEqual(
            both["n"],
            min(records[n]["pairs"]["variable"]["validBoth"] for n in ("ensayo64", "fino64")),
        )
        for name in SETS:
            record = records[name]
            self.assertEqual(sum(record["detalle"].values()), record["motivos"]["n"])
            result = record["motor"]
            self.assertEqual(result["hands"], 80)
            self.assertEqual(result["curves"], 320)
            self.assertEqual(
                record["motivos"]["n"], 960 - sum(x["readable"] for x in result["summary"].values())
            )
            self.assertEqual(
                len(record["errors"]), sum(x["total"]["fp"] for x in result["summary"].values())
            )
            for arm in arms(name):
                b = result["summary"][arm]["total"]
                self.assertEqual(b["crossings"], 160)
                self.assertEqual(b["controls"], 160)
                self.assertLessEqual(b["hit"], b["valid"])
                self.assertEqual(record["origen"][arm]["pulpejo"][0]["test"], 80)
                if arm != "original":
                    p = record["pairs"][arm]
                    self.assertEqual(p["validBoth"] + p["gained"], b["valid"])
                    self.assertEqual(
                        p["validBoth"] + p["lost"], result["summary"]["original"]["total"]["valid"]
                    )
                    self.assertEqual(
                        p["gainsHit"] - p["lossesHit"],
                        b["hit"] - result["summary"]["original"]["total"]["hit"],
                    )


if __name__ == "__main__":
    unittest.main()
