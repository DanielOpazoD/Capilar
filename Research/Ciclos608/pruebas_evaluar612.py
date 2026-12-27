"""Controles sintéticos del examen, sin necesidad de cargar el candidato."""

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from datos602 import BLOCKS
from repetir607 import TRIALS

from evaluar612 import paired, stats, verify, write
from generar612 import BANKS, WORK


def example(n=1):
    rows = []
    for i in range(n):
        for j, (k, t) in enumerate(
            [
                ("llega", 2.0),
                ("llega", 6.0),
                ("llega", 7.5),
                ("pendiente", None),
                ("pendiente", None),
                ("sombra", None),
                ("mixta", None),
                ("copia", None),
            ]
        ):
            rows.append(
                {
                    "grupo": i,
                    "serie": "a" if i % 2 else "b",
                    "id": f"{i}.{j}",
                    "caso": k,
                    "verdad": t,
                    "variante": ["llega", "neutra", "contaminada"][j] if j < 3 else k,
                }
            )
    b = np.tile([1.70, np.nan, 7.0, np.nan, 7.98, 2.3, np.nan, 1.70], n)
    d = np.tile([1.95, 6.45, np.nan, 7.95, np.nan, np.nan, 7.0, 1.95], n)
    return rows, d, b


class Audit(unittest.TestCase):
    def test_new_groups(self):
        groups = set(range(60000, 62500))
        # Tres grupos de entrenamiento disjuntos. Las variantes 0 y 1 usan el mismo.
        for start in (6300000, 6305000, 6310000):
            groups.update(range(start, start + 4096))
        for start, count in [*BLOCKS.values(), *TRIALS.values(), (6100000, 4096)]:
            groups.update(range(start, start + count))
        for start, count, _ in BANKS.values():
            ids = set(range(start, start + count))
            self.assertFalse(ids & groups)
            groups.update(ids)

    def test_non_net(self):
        rows, d, b = example()
        verify(rows, d)
        verify(rows, b)
        s = stats(rows, d, b)
        self.assertEqual((s["fp"], s["fpNuevo"], s["fpEvitado"]), (2, 1, 1))
        self.assertEqual(s["nuevas"], {"mixta": 1})
        self.assertEqual(s["evitadas"], {"sombra": 1})
        self.assertEqual(
            (s["anticipa"], s["anticipaNueva"], s["anticipaEvitada"]), (1, 1, 1)
        )
        self.assertEqual((s["comun"], s["familias"]), (1, 1))
        self.assertAlmostEqual(s["maeComun"], 0.05)
        self.assertAlmostEqual(s["maeComun607"], 0.30)
        self.assertAlmostEqual(s["sesgoComun"], -0.05)
        self.assertEqual(s["tramos"]["limite"]["n"], 1)
        self.assertEqual(s["tramos"]["lentas"]["ganadas"], 1)
        self.assertEqual(s["tramos"]["limite"]["perdidas"], 1)
        self.assertEqual(s["tramos"]["todas"]["estricto"], 2)
        self.assertEqual(stats(rows, b, b)["tramos"]["todas"]["estricto"], 1)
        self.assertEqual(stats(rows, b, b)["tramos"]["todas"]["flexible"], 2)
        json.dumps(s, allow_nan=False)

    def test_copy_and_reject(self):
        rows, d, _ = example()
        for wrong in (
            d[:-1],
            np.where(d == 1.95, 8.5, d),
            np.where(d == 1.95, np.inf, d),
        ):
            with self.assertRaises(ValueError):
                verify(rows, wrong)
        d[-1] = np.nan
        with self.assertRaisesRegex(ValueError, "idénticas"):
            verify(rows, d)
        d[-1] = d[0]
        rows[0]["fallo"] = "No hay captura"
        with self.assertRaisesRegex(ValueError, "rechazada"):
            verify(rows, d)

    def test_paired(self):
        rows, d, b = example(30)
        a = paired(rows, d, b, 200)
        self.assertEqual(a, paired(rows, d, b, 200))
        np.testing.assert_allclose(a["aciertos"], [100 / 3] * 3)
        np.testing.assert_allclose(a["cifras"], [0] * 3)
        np.testing.assert_allclose(a["maeComun"], [-0.25] * 3)
        np.testing.assert_allclose(a["sesgoComun"], [0.25] * 3)
        np.testing.assert_allclose(a["cifras_lentas"], [0] * 3)
        np.testing.assert_allclose(a["aciertos_lentas"], [50] * 3)
        self.assertNotIn("maeComun_lentas", a)
        self.assertNotIn("maeComun", paired(*example(19), repetitions=25))
        rows[-1]["serie"] = "z"
        with self.assertRaisesRegex(ValueError, "dos bancos"):
            paired(rows, d, b, 50)

    def test_paired_strata(self):
        rows, d, b = example(24)
        d[: 12 * 8] = b[: 12 * 8]
        mixed = paired(rows, d, b, 500)
        self.assertLess(mixed["aciertos"][1], mixed["aciertos"][2])
        for r in rows:
            r["serie"] = str(r["grupo"] // 12)
        fixed = paired(rows, d, b, 500)
        np.testing.assert_allclose(fixed["aciertos"], [100 / 6] * 3)

    @unittest.skipUnless((WORK / "copias612_607.npz").is_file(), "requiere réplica")
    def test_export_equivalence(self):
        # Comparar 607 con su propio vector. La prueba jamás lee nuevas redes.
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            banks = [k for k in BANKS if (WORK / f"{k}_607.npz").is_file()]
            for k in banks:
                for suffix in (".json", "_607.npz"):
                    (root / (k + suffix)).symlink_to(WORK / (k + suffix))
                with np.load(WORK / f"{k}_607.npz") as ref:
                    np.save(root / f"{k}_espejo.npy", ref["d"])
            with redirect_stdout(io.StringIO()):
                results = write(root, "espejo", banks)
            self.assertEqual(
                results, json.loads((root / "Resultadosespejo.json").read_bytes())
            )
            x = results["total"]
            self.assertTrue(x["sinNuevas"])
            self.assertEqual(x["modelos"]["607"], x["modelos"]["espejo"])
            for v in x["diferencias"]["607"].values():
                np.testing.assert_allclose(v, [0] * 3)
            lines = (root / "Prediccionesespejo.csv").read_text().splitlines()
            self.assertEqual(len(lines), x["modelos"]["607"]["secuencias"] + 1)
            if x["completa"]:
                self.assertEqual(len(lines), 25121)

    @unittest.skipUnless(
        (WORK / "principal612_607.npz").is_file(), "requiere señal simulada"
    )
    def test_baseline(self):
        from lector607 import predict_signal

        for key in BANKS:
            path = WORK / (key + "_607.npz")
            if not path.is_file():
                continue
            with self.subTest(serie=key):
                with np.load(path) as f:
                    d = f["d"]
                rows = json.loads((WORK / (key + ".json")).read_bytes())
                verify(rows, d)
                with np.load(WORK / key / "raw00000.npz") as f:
                    self.assertEqual(set(f.files), {"z", "q", "pos"})
                    z, q, p = f["z"], f["q"], f["pos"]
                finite = np.flatnonzero(np.isfinite(d[: len(z)]))
                for i in {0, 6, *finite[:2]}:
                    single = predict_signal(z[i], q[i], p[i], "607")[0]
                    if np.isfinite(d[i]):
                        self.assertAlmostEqual(single, d[i], delta=0.001)
                    else:
                        self.assertIsNone(single)


if __name__ == "__main__":
    unittest.main()
