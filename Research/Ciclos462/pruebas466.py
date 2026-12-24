"""Pruebas del experimento sellado y del recálculo local."""

import csv, json, unittest
from collections import Counter
import numpy as np
from datos464 import HERE, ambiguity
from metricas466 import compare, mark, PRIOR
from politica465 import reader, INPUTS


class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(
            map(json.loads, (HERE / "Evaluacion466.jsonl").read_text().splitlines())
        )
        cls.report = json.loads((HERE / "Resultados466.json").read_text())

    def test_fuentes(self):
        import hashlib

        seal = json.loads((HERE / "Sello466.json").read_text())
        for name, digest in seal.items():
            file = HERE / name
            if name.startswith("../") and not file.exists():
                continue
            self.assertEqual(
                hashlib.sha256(file.read_bytes()).hexdigest(), digest, name
            )

    def test_archivos(self):
        with (HERE / "Evaluacion466.csv").open() as f:
            tab = list(csv.reader(f))
        self.assertEqual(len(tab), 433)
        self.assertEqual(len({len(line) for line in tab}), 1)
        self.assertEqual(len(set(tab[0])), len(tab[0]))
        self.assertEqual([r[0] for r in tab[1:]], [r["key"] for r in self.rows])
        self.assertEqual(len({r["sha"] for r in self.rows}), 432)
        self.assertEqual(
            Counter(r["case"] for r in self.rows),
            dict(llega=144, detenida=144, nula=144),
        )
        hands = Counter(r["seed"] for r in self.rows)
        self.assertEqual(len(hands), 48)
        self.assertEqual(set(hands.values()), {9})
        self.assertFalse(
            set(hands)
            & set(json.loads((HERE / "nube/matrices.json").read_text())["seeds460"])
        )

    def test_sin_etiquetas(self):
        self.assertFalse(
            set(INPUTS)
            & {
                "key",
                "T",
                "tag",
                "seed",
                "case",
                "sha",
                "crf",
                "pair",
                "neighbor",
                "glove",
                "light",
                "start",
                "limit",
            }
        )
        for r in self.rows:
            out, m = reader({k: r[k] for k in INPUTS})
            self.assertEqual((out, m), (r["466"], r["reason"]))
            if out and out["side"] == -1:
                self.assertTrue(0 < out["t"] < 8)
                if r["460"]:
                    self.assertLessEqual(abs(out["t"] - r["460"]["t"]), 0.465001)

    def test_ausencia(self):
        self.assertIsNone(reader({"valid": False})[0])
        bad = [r for r in self.rows if not r["valid"]]
        self.assertGreaterEqual(len(bad), 6)
        self.assertTrue(all(r["466"] is None for r in bad))
        for r in self.rows:
            if r["466"] and not r["460"]:
                self.assertGreaterEqual(r["center"]["score"], 0.45)
                self.assertLessEqual(r["deep"]["ambiguity"], 0.5)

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
            self.assertEqual(self.report["safety"][m], compare(self.rows, "466", m))
        for m, v in self.report["total"].items():
            self.assertEqual(v, compare(self.rows, m, "460"))
            self.assertEqual(v["emitted"] + v["abstain"], 432)
            self.assertEqual(v["eligible"], 108)
            self.assertEqual(v["control"], 288)

    def test_extension(self):
        extra = list(
            map(json.loads, (HERE / "Extra466.jsonl").read_text().splitlines())
        )
        self.assertEqual(len(extra), 144)
        self.assertEqual(len({r["seed"] for r in extra}), 16)
        self.assertFalse({r["seed"] for r in extra} & {r["seed"] for r in self.rows})
        summary = json.loads((HERE / "Resumen466.json").read_text())
        for m in PRIOR:
            self.assertEqual(summary["safety"][m], compare(self.rows + extra, "466", m))
        stats = json.loads((HERE / "Contraste466.json").read_text())
        self.assertEqual(stats["extra"]["vetoes"], [])
        self.assertFalse(stats["extra"]["improved"])
        self.assertFalse(self.report["promote"])

    def test_gpu(self):
        meta = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(meta["verified"])
        self.assertEqual(meta["networks"], 16)
        self.assertEqual(meta["steps"], 28800)
        restore = json.loads((HERE / "nube/Restauracion.json").read_text())
        self.assertEqual(
            sum(abs(restore[k]) for k in ["serviceDelta", "roleDelta", "pilotBuckets"]),
            0,
        )
        a = np.zeros((38, 124))
        self.assertEqual(ambiguity(a, a), 1.0)
        self.assertLess(ambiguity(a, a + 0.1), 0.1)


if __name__ == "__main__":
    unittest.main()
