"""Regresiones que funcionan también desde el archivo distribuible."""

import unittest
import json
from collections import Counter
from evaluar490 import ARCHIVE, apply, check, label
from rutas490 import HERE
from metricas490 import mark, compare, band, TAGS
from verificar490 import verify_revision, build
from revision490 import revised
from politica490 import reader, timing
from especificidad490 import central


class Protocolo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(map(json.loads, ARCHIVE.read_text().splitlines()))

    def test_integridad(self):
        verify_revision()
        check(self.rows)

    def test_definicion(self):
        o = dict(side=-1, t=7.25, at=10.0)
        for v, y in ((7.75, 0), (7.749, 1)):
            a = mark(dict(T=v, start=0), o)
            self.assertEqual(a["hit"], y)
        self.assertEqual(mark(dict(T=8.0, start=0), o)["wrong"], 1)
        self.assertEqual(
            mark(dict(T=8.0, start=0), dict(o, t=None, side=1))["correctLong"], 1
        )
        self.assertTrue(band({"T": 7.5}) and band({"T": 8.5}))
        self.assertFalse(band({"T": None}) or band({"T": 8.5001}))

    def test_prematuros_y_controles(self):
        o = dict(side=-1, t=7.55, at=9.6)
        self.assertEqual(mark(dict(T=7.55, start=2.1), o)["early"], 1)
        for case in ("nula", "detenida"):
            r = dict(T=None, case=case)
            self.assertEqual(mark(r, o)[case], 1)
            self.assertEqual(mark(r, None)["fp"], 0)
        self.assertIsNone(reader(dict(valid=False))[0])

    def test_sin_etiquetas(self):
        fields = "valid origin trajectory recenter stability local clock long boundary deep 478R gapEnd slopeEnd gap8 opt occlusion fixed stationary".split()
        for r in self.rows:
            data = apply({k: r[k] for k in fields})
            for k in ("484", "484R", "486", "489T", "490", "reason"):
                self.assertEqual(data[k], r[k])
            self.assertEqual(revised(data), revised(r))

    def test_fuentes(self):
        batches = json.loads((HERE / "nube/matrices.json").read_text())["seeds"]
        a, b = (set(batches[k]) for k in ("entrena", "verifica"))
        self.assertEqual((len(a), len(b), len(a & b)), (387, 85, 0))
        for tag in TAGS:
            rows = [r for r in self.rows if r["tag"] == tag]
            hands = Counter(r["seed"] for r in rows)
            self.assertEqual((len(hands), set(hands.values())), (32, {9}))
            self.assertFalse(set(hands) & (a | b | set(range(31041001, 31041017))))
            self.assertEqual(
                Counter(r["crf"] for r in rows if band(r)), {0: 24, 18: 24, 28: 24}
            )

    def test_mismos_bytes(self):
        seen = {}
        pairs = []
        for r in self.rows:
            old = seen.setdefault(r["sha"], r)
            if old is r:
                continue
            pairs.append((old, r))
            self.assertEqual(old["seed"], r["seed"])
            self.assertEqual({old["case"], r["case"]}, {"llega", "detenida"})
            self.assertEqual(r["crf"], 28)
            self.assertEqual(label(revised(old)[0]), label(revised(r)[0]))
        self.assertEqual(len(pairs), 5)
        self.assertEqual(sum(band(a) or band(b) for a, b in pairs), 2)

    def test_mismo_lado(self):
        rows = build([dict(r) for r in self.rows])
        for k in ("486", "489T", "490R", "centro"):
            stats = compare(rows, k)
            for name in ("fp", "wrong", "point", "long"):
                self.assertEqual(stats["new_" + name] + stats["lost_" + name], 0)
        for r in rows:
            p = r["478R"]
            if p and p["side"] == -1:
                for q in (timing(r), r["486"], central(r)):
                    self.assertLessEqual(abs(q["t"] - p["t"]), 0.300001)

    def test_cobertura(self):
        saved = json.loads((HERE / "Resultados490.json").read_text())["conjunto"]
        for group, rr in [
            ("banda", [r for r in self.rows if band(r)]),
            ("total", self.rows),
        ]:
            for k, v in saved["groups"][group].items():
                self.assertEqual(v, compare(rr, k))
                n = sum(
                    v.get(f, 0)
                    for f in ("abstain", "fp", "wrong", "point", "correctLong")
                )
                self.assertEqual(n, len(rr))
        self.assertEqual(saved["groups"]["banda"]["490"]["files"], 216)
        self.assertEqual(saved["groups"]["total"]["490"]["control"], 576)

    def test_confirmacion_secundaria(self):
        rows = build([dict(r) for r in self.rows if r["tag"] != "examen"])
        data = json.loads((HERE / "Revision490.json").read_text())["confirmacion"]
        for k in ("478R", "486", "490R", "490", "centro"):
            self.assertEqual(data["groups"]["total"][k], compare(rows, k))
        self.assertEqual(len(rows), 576)


if __name__ == "__main__":
    unittest.main()
