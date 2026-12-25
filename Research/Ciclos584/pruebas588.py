import csv
import hashlib
import json
import unittest

import numpy as np

from banco584 import HERE, WORK
from lector588 import file, read
from pruebas587 import BANKS


class Lectura(unittest.TestCase):
    def test_cierre(self):
        for key, digest in json.loads((HERE / "Cierre588.json").read_text())[
            "archivos"
        ].items():
            self.assertEqual(
                hashlib.sha256((HERE / key).read_bytes()).hexdigest(), digest, key
            )

    def test_rechazo(self):
        x = np.zeros((101, 12))
        b = np.zeros((101, 4))
        t = np.arange(101) / 10
        self.assertIsNone(read(t, x, b)["candidatoT90"])
        x[:, 9:] = 1
        self.assertIsNone(read(t + 0.1, x, b)["candidatoT90"])
        self.assertIsNone(read(t, x, b[:, :2])["candidatoT90"])
        self.assertIsNone(file(HERE / "Plan.md")["candidatoT90"])

    def test_tabla(self):
        with (HERE / "Comparacion588.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 22392)
        for group in BANKS[2:] + ["retoB", "solapeB"]:
            records = [r for r in rows if r["banco"] == group]
            metrics = json.loads((HERE / "Replica588B.json").read_text())[group]
            self.assertEqual(len(records), metrics["total"])
            for k in ["c582", "c588", "c588b"]:
                m = metrics[k]
                fp = sum(
                    bool(r[k]) and not r["t90_programado"] and r["causa"] != "pendiente"
                    for r in records
                )
                self.assertEqual(fp, m["fp"])
                self.assertEqual(
                    sum(bool(r[k]) and r["causa"] == "pendiente" for r in records),
                    m["anticipa"],
                )
                errors = [
                    abs(float(r[k]) - float(r["t90_programado"]))
                    for r in records
                    if r[k] and r["t90_programado"]
                ]
                self.assertEqual(
                    sum(e < 0.5 for e in errors), m["bandas"]["todos"]["aciertos"]
                )
            self.assertTrue(all(r["c588b"] in ("", r["c588"]) for r in records))

    @unittest.skipUnless(
        (WORK / "retoB_veto.npz").exists(), "Requiere matrices de evaluación"
    )
    def test_individual(self):
        for name in [
            "nuevo",
            "adverso",
            "cuadros",
            "reto",
            "solape",
            "retoB",
            "solapeB",
        ]:
            z = np.load(WORK / f"{name}_decision.npz")["c588"]
            b = np.load(WORK / f"{name}_veto.npz")["c588b"]
            with np.load(WORK / f"{name}_x.npz") as f:
                a = f["luz"]
                u = f["brillo"]
            for take in [
                np.isfinite(b),
                ~np.isfinite(z),
                np.isfinite(z) & ~np.isfinite(b),
            ]:
                for j in np.flatnonzero(take)[:2]:
                    for mode, out in [("588", z), ("588B", b)]:
                        val = read(np.arange(101) / 10, a[j], u[j], mode)[
                            "candidatoT90"
                        ]
                        if np.isfinite(out[j]):
                            self.assertAlmostEqual(out[j], val, delta=1.0e-4)
                        else:
                            self.assertIsNone(val)


if __name__ == "__main__":
    unittest.main()
