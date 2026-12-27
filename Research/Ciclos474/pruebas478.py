"""Integridad de la comparación, incluso sin disponer de los MP4 locales."""

import csv, json, unittest
from collections import Counter
from hashlib import sha256
from datos476 import HERE
from verificar478 import seal, read, ok
from politica478 import reader
from revision478 import revised
from metricas478 import mark, stats, PRIOR, ABLATIONS


class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary = read("Evaluacion478.jsonl")
        cls.extra = read("Extra478.jsonl")
        cls.report = json.loads((HERE / "Verificacion478.json").read_text())

    def test_sello(self):
        seal()
        for name, proof in json.loads((HERE / "Sello478.json").read_text()).items():
            self.assertEqual(
                sha256((HERE / name).read_bytes()).hexdigest(), proof, name
            )

    def test_manos(self):
        data = json.loads((HERE / "nube/matrices.json").read_text())
        a, b = data["seeds"].values()
        self.assertEqual((len(a), len(b)), (179, 37))
        self.assertTrue(set(a).isdisjoint(b))
        seen = set(a + b)
        for rows, count in [(self.primary, 48), (self.extra, 24)]:
            hands = Counter(r["seed"] for r in rows)
            self.assertEqual(len(hands), count)
            self.assertEqual(set(hands.values()), {9})
            self.assertTrue(seen.isdisjoint(hands))
            seen.update(hands)
            self.assertEqual(
                Counter(r["case"] for r in rows),
                dict(llega=3 * count, nula=3 * count, detenida=3 * count),
            )

    def test_sin_verdad(self):
        self.assertIsNone(reader({"valid": False})[0])
        self.assertIsNone(revised({"valid": False})[0])
        for r in self.primary + self.extra:
            inputs = {
                k: r[k]
                for k in "valid origin 472R contact hidden long deep spatial gapEnd slopeEnd opt".split()
            }
            self.assertEqual(reader(inputs), (r["478"], r["reason"]))
            if "478R" in r:
                self.assertEqual(revised(inputs), (r["478R"], r["revision"]))
            for out in (reader(inputs)[0], revised(inputs)[0]):
                if not out:
                    continue
                self.assertTrue(r["valid"])
                self.assertLessEqual(out["at"], r["origin"] + 9.900001)
                if out["side"] == 1:
                    self.assertIsNone(out["t"])
                else:
                    self.assertTrue(0 < out["t"] < 8)
        for r in self.primary:
            for name, flag in ABLATIONS.items():
                self.assertEqual(reader(r, **{flag: False})[0], r[name])

    def test_parejas(self):
        counts = Counter(r["sha"] for r in self.primary)
        self.assertEqual(len(counts), 430)
        for digest, n in counts.items():
            if n == 1:
                continue
            a, b = [r for r in self.primary if r["sha"] == digest]
            self.assertEqual({a["case"], b["case"]}, {"llega", "detenida"})
            self.assertEqual(a["478"], b["478"])
            self.assertEqual(revised(a), revised(b))

    def test_limites(self):
        r = dict(case="llega", T=8.0, start=0.0)
        self.assertEqual(mark(r, dict(side=-1, t=7.99, at=9.9))["wrong"], 1)
        self.assertEqual(mark(r, dict(side=1, t=None, at=7.99))["fp"], 1)
        self.assertEqual(mark(r, dict(side=1, t=None, at=8.0))["correctLong"], 1)
        self.assertFalse(mark(dict(r, T=7.5), dict(side=-1, t=7.0, at=9.9))["hit"])

    def test_metricas(self):
        for name, rows in [("retrospectiva", self.primary), ("extra", self.extra)]:
            data = [dict(r, **{"478R": revised(r)[0]}) for r in rows]
            for m in PRIOR:
                self.assertEqual(stats(data, "478R", m), self.report[name]["safety"][m])
            for m, v in self.report[name]["total"].items():
                self.assertEqual(stats(data, m), v)
                self.assertEqual(v["emitted"] + v["abstain"], len(rows))
        self.assertEqual(self.report["passesExtra"], ok(self.report["extra"]))

    def test_csv(self):
        for p, n in [("Comparacion478.csv", 648), ("Evaluacion478.csv", 432)]:
            with (HERE / p).open() as f:
                tab = list(csv.reader(f))
            self.assertEqual(len(tab), n + 1)
            self.assertEqual(len(set(map(len, tab))), 1)
            self.assertEqual(len(set(tab[0])), len(tab[0]))

    def test_nube(self):
        d = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(d["verified"])
        self.assertEqual(
            (d["networks"], d["steps"], d["presentations"]), (16, 20000, 3200000)
        )
        restore = json.loads((HERE / "nube/Restauracion.json").read_text())
        self.assertFalse(
            any(restore[k] for k in ("serviceDelta", "roleDelta", "pilotBuckets"))
        )


if __name__ == "__main__":
    unittest.main()
