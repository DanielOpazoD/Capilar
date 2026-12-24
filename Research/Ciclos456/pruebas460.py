"""Pruebas de las decisiones, integridad y comparación externa."""

import json
import unittest
import tempfile
from pathlib import Path
from collections import defaultdict
import numpy as np
from datos458 import HERE
from politica460 import INPUTS, reader
from metricas460 import mark, compare
from revision460 import verify, safeguard, assess
import recepcion460


class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(
            map(json.loads, (HERE / "Evaluacion460.jsonl").read_text().splitlines())
        )
        cls.report = json.loads((HERE / "Resultados460.json").read_text())

    def test_seal(self):
        verify()
        net = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(net["verified"])
        self.assertEqual(net["networks"], 16)
        restore = json.loads((HERE / "nube/Restauracion.json").read_text())
        for k in ("roleDelta", "serviceDelta", "pilotBuckets"):
            self.assertEqual(restore[k], 0)

    def test_decisions(self):
        for r in self.rows:
            out, reason = reader({k: r[k] for k in INPUTS})
            self.assertEqual(out, r["460"])
            self.assertEqual(reason, r["reason"])
            if out and r["448"] and out["side"] == -1:
                self.assertLessEqual(abs(out["t"] - r["448"]["t"]), 0.2500001)
        self.assertFalse(
            set(INPUTS)
            & {
                "T",
                "start",
                "seed",
                "key",
                "case",
                "neighbor",
                "sha",
                "crf",
                "light",
                "tag",
                "motion",
            }
        )

    def test_collisions(self):
        by = defaultdict(list)
        for r in self.rows:
            by[r["sha"]].append(r)
        self.assertEqual(len(by), 431)
        a, b = next(pair for pair in by.values() if len(pair) == 2)
        self.assertNotEqual(a["T"], b["T"])
        self.assertEqual(a["460"], b["460"])
        self.assertIsNone(a["460"])

    def test_metrics(self):
        for name, val in self.report["total"].items():
            self.assertEqual(val, compare(self.rows, name))
        self.assertEqual(self.report["total"]["460"]["new_fp"], 0)
        self.assertEqual(self.report["versus454"]["total"]["new_fp"], 2)
        self.assertFalse(self.report["promote"])

    def test_boundaries(self):
        def m(t, point=7, at=9.9):
            return mark(
                dict(T=t, start=0, case="detenida"), dict(at=at, t=point, side=-1)
            )

        self.assertTrue(m(None)["fp"])
        self.assertTrue(m(8)["wrong"])
        self.assertTrue(m(7, at=6.99)["early"])
        self.assertFalse(m(7.5)["hit"])
        self.assertTrue(m(7.49)["hit"])

    def test_contrast(self):
        from reloj460 import shape
        from inferir458 import predict

        for fn in (predict, shape):
            with self.assertRaises(ValueError):
                fn(np.full((1, 38, 124), np.nan))
        self.assertIsNone(safeguard({"t": 7}, None, 0.05))

    def test_external(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for i in range(4):
                (root / f"{i}.mov").write_bytes(bytes([i]))
            dest = root / "out.json"

            def fake(path):
                return dict(T90=dict(side=-1, t=6), revision=None, reason="ok")

            self.assertEqual(recepcion460.freeze(root, dest, fake), 4)
            with self.assertRaises(FileExistsError):
                recepcion460.freeze(root, dest, fake)
            keys = json.loads(dest.read_text())
            refs = root / "ref.csv"
            refs.write_text(
                "sha256,seleccion,referencia,segundos\n"
                + "".join(
                    k + ",incluida," + v + "\n"
                    for k, v in zip(
                        keys,
                        ["T90,6.2", "T95,7", "visual,4", "sin_cruce_T90,"],
                        strict=True,
                    )
                )
            )
            out = {
                r["referencia"]: r
                for r in recepcion460.compare(dest, refs)
                if r["lector"] == "460"
            }
            self.assertEqual(out["T90"]["aciertos"], 1)
            self.assertNotIn("aciertos", out["T95"])
            self.assertNotIn("fp", out["visual"])
            self.assertEqual(out["sin_cruce_T90"]["fp"], 1)
            refs.write_text(refs.read_text().splitlines()[0] + "\n")
            with self.assertRaises(ValueError):
                recepcion460.compare(dest, refs)

    def test_extra(self):
        extra = list(
            map(json.loads, (HERE / "Extra460.jsonl").read_text().splitlines())
        )
        self.assertEqual(len(extra), 144)
        self.assertFalse({r["seed"] for r in self.rows} & {r["seed"] for r in extra})
        self.assertEqual(
            assess(extra),
            json.loads((HERE / "Revision460.json").read_text())["prospectivo"],
        )


if __name__ == "__main__":
    unittest.main()
