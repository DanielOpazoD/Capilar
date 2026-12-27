"""Pruebas del archivo portátil sin requerir el directorio de videos del banco."""

import base64
import hashlib
import json
import unittest

from piloto447 import HERE, select


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (HERE / "Piloto447.html").read_text()
        cls.clips = json.loads(cls.html.split("const clips=", 1)[1].split(";\n", 1)[0])
        cls.primary, cls.pairs = cls.clips[:12], cls.clips[12:]

    def test_bundle(self):
        self.assertEqual(len(self.clips), 18)
        self.assertEqual(len({r["key"] for r in self.clips}), 18)
        self.assertIn("default-src 'none'", self.html)
        self.assertNotIn("localStorage", self.html)
        videos = set()
        for r in self.clips:
            self.assertTrue(r["src"].startswith("data:video/mp4;base64,"))
            movie = base64.b64decode(r["src"].split(",")[1], validate=True)
            self.assertEqual(movie[4:8], b"ftyp")
            videos.add(hashlib.sha256(movie).digest())
        self.assertEqual(len(videos), 18)
        self.assertIn((HERE / "piloto447.js").read_text(), self.html)

    def test_controls_and_pairs(self):
        baseline = {r["pair"]: r for r in self.primary}
        self.assertEqual(len(baseline), 12)
        self.assertTrue(all(not r["neighbor"] for r in self.primary))
        self.assertEqual(len([r for r in self.primary if r["T"] is not None]), 8)
        self.assertEqual(len([r for r in self.primary if r["recovery"] is None]), 2)
        self.assertEqual(
            sorted(r["limit"] for r in self.primary if r["limit"]), [0.7, 0.895]
        )
        self.assertEqual(len({r["pair"] for r in self.pairs}), 6)
        for mate in self.pairs:
            self.assertTrue(mate["neighbor"])
            for k in ("case", "T", "limit", "start", "crossings", "recovery"):
                self.assertEqual(mate[k], baseline[mate["pair"]][k])

    def test_crossings(self):
        for r in self.clips:
            self.assertEqual(r["T"], r["crossings"]["90.0"])
            self.assertEqual(len(r["crossings"]), 71)
            for i in range(120, 191):
                curve = r["recovery"] or []
                expected = next(
                    (j / 30 for j, v in enumerate(curve) if v >= i / 200 - 1e-10), None
                )
                self.assertEqual(expected, r["crossings"][str(i / 2)])

    def test_reproduce_if_available(self):
        from banco444 import GROUPS, ROOT

        files = [ROOT / f"meta/{s}.json" for s in GROUPS["desarrollo"]]
        if not all(p.exists() for p in files):
            self.skipTest("Metadatos de desarrollo ausentes")
        pool = [r for p in files for r in json.loads(p.read_text())]
        picked = select(pool[::-1])
        self.assertEqual([r["key"] for r in self.clips], [r["key"] for r in picked])
        self.assertEqual(len({r["seed"] for r in picked}), 12)
        for r in picked:
            self.assertEqual(sum(k["sha"] == r["sha"] for k in pool), 1)
        for b in range(4):
            self.assertEqual(
                sorted(
                    r["contrast"]
                    for r in picked[:12]
                    if r["case"] == "llega" and r["band"] == b
                ),
                [1.1, 2.65],
            )
