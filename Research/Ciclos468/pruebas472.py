"""Pruebas de integridad del ensayo y aislamiento entre simulador y lector."""

import csv, json, unittest
from collections import Counter
from hashlib import sha256
import numpy as np
from datos470 import HERE
from metricas472 import compare, mark, PRIOR
from politica472 import reader


def read(name):
    return json.loads((HERE / name).read_text())


class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(
            map(json.loads, (HERE / "Evaluacion472.jsonl").read_text().splitlines())
        )
        cls.report = read("Resultados472.json")

    def test_sello(self):
        for file, proof in read("Sello472.json").items():
            if file.startswith("../") and not (HERE / file).exists():
                continue
            self.assertEqual(
                sha256((HERE / file).read_bytes()).hexdigest(), proof, file
            )

    def test_archivos(self):
        with (HERE / "Evaluacion472.csv").open() as f:
            tab = list(csv.reader(f))
        self.assertEqual(len(tab), 433)
        self.assertEqual(len({len(line) for line in tab}), 1)
        self.assertEqual(len(set(tab[0])), len(tab[0]))
        self.assertEqual([r[0] for r in tab[1:]], [r["key"] for r in self.rows])
        self.assertEqual(
            Counter(r["case"] for r in self.rows),
            dict(llega=144, detenida=144, nula=144),
        )
        hands = Counter(r["seed"] for r in self.rows)
        self.assertEqual(len(hands), 48)
        self.assertEqual(set(hands.values()), {9})
        a, b = read("nube/matrices.json")["seeds"].values()
        self.assertEqual(len(set(a + b)), 96)
        self.assertFalse(set(a + b) & hands.keys())

    def test_colision(self):
        counts = Counter(r["sha"] for r in self.rows)
        self.assertEqual(len(counts), 431)
        pair = [r for r in self.rows if counts[r["sha"]] == 2]
        self.assertEqual({r["case"] for r in pair}, {"llega", "detenida"})
        self.assertEqual(pair[0]["472"], pair[1]["472"])
        self.assertEqual(pair[0]["reason"], pair[1]["reason"])

    def test_sin_etiquetas(self):
        keys = "valid origin surface regional deep spatial 466S opt gapEnd gpu center".split()
        self.assertIsNone(reader({"valid": False})[0])
        for r in self.rows:
            out, why = reader({k: r[k] for k in keys})
            self.assertEqual((out, why), (r["472"], r["reason"]))
            if not out:
                continue
            self.assertTrue(r["valid"])
            self.assertLessEqual(out["at"], r["origin"] + 9.900001)
            if out["side"] == -1:
                self.assertTrue(0 < out["t"] < 8)
            if not r["466S"]:
                self.assertGreaterEqual(r["surface"]["score"], 0.6)
                self.assertGreaterEqual(r["regional"]["score"], 0.2)
                self.assertGreaterEqual(r["spatial"]["event"], 0.7)

    def test_limites(self):
        def rate(t, at=9.9):
            return mark(
                dict(T=t, start=0, case="detenida"), dict(side=-1, t=7.0, at=at)
            )

        self.assertEqual(rate(7.5)["hit"], 0)
        self.assertEqual(rate(7.49)["hit"], 1)
        self.assertEqual(rate(8)["wrong"], 1)
        self.assertEqual(rate(None)["fp"], 1)
        self.assertEqual(rate(7, 6.999)["fp"], 1)

    def test_recuento(self):
        for m in PRIOR:
            self.assertEqual(self.report["safety"][m], compare(self.rows, "472", m))
        for m, v in self.report["total"].items():
            self.assertEqual(v, compare(self.rows, m, "466S"))
            self.assertEqual(v["emitted"] + v["abstain"], 432)
            self.assertEqual(v["eligible"], 108)
            self.assertEqual(v["control"], 288)
        self.assertEqual(self.report["total_lentos"]["472"]["eligible"], 90)

    def test_gpu(self):
        meta = read("nube/Nube.json")
        self.assertTrue(meta["verified"])
        self.assertEqual(meta["networks"], 16)
        self.assertEqual(meta["steps"], 20800)
        self.assertEqual(meta["gpu"], {"NVIDIA L4": 4})
        restore = read("nube/Restauracion.json")
        self.assertEqual(
            sum(abs(restore[k]) for k in ["serviceDelta", "roleDelta", "pilotBuckets"]),
            0,
        )

    def test_perturbacion(self):
        from diagnostico470 import shift

        x = np.zeros((3, 19, 124), dtype="f")
        x[:, :, 3:116:4] = 1
        x[0, :, :100] = 0
        y = shift(x, 1)
        np.testing.assert_array_equal(x[0], y[0])
        np.testing.assert_array_equal(x[:, :, 100:], y[:, :, 100:])
        self.assertGreater(np.abs(x - y).sum(), 0)

    def test_extension(self):
        extra = list(
            map(json.loads, (HERE / "Extra472.jsonl").read_text().splitlines())
        )
        self.assertEqual(len(extra), 144)
        self.assertEqual(len({r["seed"] for r in extra + self.rows}), 64)
        summary = read("Contraste472.json")
        for m in PRIOR:
            self.assertEqual(
                summary["pooled"]["safety"][m], compare(self.rows + extra, "472", m)
            )
        for r in extra:
            self.assertEqual(reader(r), (r["472"], r["reason"]))


if __name__ == "__main__":
    unittest.main()
