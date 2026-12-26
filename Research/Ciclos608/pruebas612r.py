"""Comprobar la regla final en casos de un solo video y los criterios de promoción."""

import json
import unittest

import numpy as np

from confirmar612 import CONFIRM
from lector612 import analyze, predict
from patron608 import family602
from reconstruir610 import HERE, WORK


class Revision(unittest.TestCase):
    def test_failure(self):
        fam, _ = family602("otrasLuces", 6402955)
        row = fam[6]
        self.assertLess(max(row[2]), 0.9)
        self.assertAlmostEqual(predict(*row[3:6], "612")[0], 5.9177, delta=0.002)
        self.assertIsNone(predict(*row[3:6], "612R")[0])

    def test_examples(self):
        examples = json.loads((HERE / "Ejemplos612R.json").read_text())
        for sample in examples[1:]:
            seed, idx = map(int, sample["id"].split("."))
            rows, _ = family602(CONFIRM[sample["serie"]][2], seed)
            d = predict(*rows[idx][3:6])[0]
            if sample["actual"] is None:
                self.assertIsNone(d)
            else:
                self.assertAlmostEqual(d, sample["actual"], delta=0.002)
        self.assertEqual(examples[-1]["red"], examples[-2]["red"])
        self.assertNotEqual(examples[-1]["ideal"], examples[-2]["ideal"])

    def test_gate(self):
        a = json.loads((HERE / "Resultados612R.json").read_text())
        old = json.loads((HERE / "Retrospectiva612R.json").read_text())
        for group in list(old.values()) + [x["modelos"] for x in a.values()]:
            self.assertEqual(
                group["612R"]["fpNuevo"] + group["612R"]["anticipaNueva"], 0
            )
        self.assertTrue(a["total"]["completa"])
        t = a["total"]["modelos"]
        b, c = t["607"], t["612R"]
        self.assertLess(c["maeComun"], c["maeComun607"])
        self.assertLess(c["fp"], b["fp"])
        self.assertLess(c["tramos"]["todas"]["mae"], b["tramos"]["todas"]["mae"])
        for k in ("cifras", "estricto"):
            self.assertGreater(c["tramos"]["todas"][k], b["tramos"]["todas"][k])

    @unittest.skipUnless(
        (WORK / "swiftR_612R.npy").exists(), "Se requiere la confirmación Swift"
    )
    def test_swift(self):
        rows = json.loads((WORK / "swiftR.json").read_text())
        d = np.load(WORK / "swiftR_612R.npy")
        for m in (np.isfinite(d), np.isnan(d), [bool(r.get("fallo")) for r in rows]):
            for i in np.flatnonzero(m)[:5]:
                doc = json.loads(
                    (WORK / "swiftR/camara600" / rows[i]["id"]).read_bytes()
                )
                t = analyze(doc, 4_000_000)["T90_s"]
                if np.isfinite(d[i]):
                    self.assertAlmostEqual(t, d[i], delta=0.002)
                else:
                    self.assertIsNone(t)


if __name__ == "__main__":
    unittest.main()
