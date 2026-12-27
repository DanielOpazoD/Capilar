"""Pruebas reproducibles y auditoría de desarrollo de la malla."""

import json
import sys
import unittest
from pathlib import Path

import numpy as np

from zonas516 import INNER, TIMES, predict


def example(t=8.1, stop=0, drift=0):
    x = np.zeros((19, 372))
    a = x[:, 248:364].reshape(19, 29, 4)
    a[:, :, 3] = 1
    a[:, :, 1] = drift * np.sin(TIMES[:, None])
    deficit = 10 ** (-(TIMES[:, None] - 0.1) / (np.asarray(t) - 0.1))
    a[:, :25, 1] += np.log1p(0.4 * 0.13 * np.maximum(deficit, stop)) / 0.4
    return x


class Prueba516(unittest.TestCase):
    def test_confirmacion(self):
        straight = predict(example(8.4))
        stop = predict(example(8.4, 0.11))
        self.assertTrue(straight["confirmed"])
        self.assertFalse(stop["confirmed"])
        for k in ("time", "times", "weights", "curve", "late", "spread", "center"):
            self.assertEqual(straight[k], stop[k])
        self.assertAlmostEqual(straight["time"], 8.4, delta=0.2)
        self.assertEqual(straight["n"], 25)
        self.assertAlmostEqual(sum(straight["weights"]), 1)
        json.dumps([straight, stop], allow_nan=False)

    def test_agregar_curvas(self):
        q = predict(example(np.where(INNER, 5, 8.4)))
        self.assertLess(q["time"], np.median(q["times"]) - 0.5)
        self.assertGreater(q["time"], q["center"] + 1)
        self.assertAlmostEqual(np.interp(q["time"], TIMES, q["curve"]), 0.1)
        self.assertLess(q["times"][12], q["times"][0])

    def test_ignorar_brillo_y_mascaras(self):
        x = example(drift=0.03)
        self.assertAlmostEqual(predict(x)["time"], predict(example())["time"])
        a = x[:, 248:364].reshape(19, 29, 4)
        a[:, 0, 3] = 0
        a[14, 1:4, 3] = 0
        a[16:, 28, 3] = 0
        q = predict(x)
        self.assertIsNone(q["times"][0])
        self.assertEqual(q["n"], 24)
        a[a[..., 3] == 0, :3] = 50
        self.assertEqual(predict(x), q)
        a[:, 25:, 3] = 0
        self.assertIsNone(predict(x)["time"])

    def test_soporte_y_corrobora(self):
        x = example()
        t = predict(x)["time"]
        a = x[:, 248:364].reshape(19, 29, 4)
        a[16:, :25, 3] = 0
        q = predict(x)
        self.assertEqual(q["time"], t)
        self.assertFalse(q["confirmed"])
        self.assertEqual(q["coverage"], 0)
        self.assertEqual(q["event"], 0)
        a[:, :25, :3] = 0
        self.assertIsNone(predict(x)["time"])

    def test_datos_invalidos(self):
        for x in (np.zeros((19, 371)), np.full((19, 372), np.nan)):
            with self.assertRaises(ValueError):
                predict(x)


def history():
    """Solo históricos auxiliares de desarrollo. Una fila por codificación."""
    for k in (502, 508, 514):
        base = Path(__file__).resolve().parent.parent / f"Ciclos{k - 4}"
        rows = list(
            map(json.loads, (base / f"Evaluacion{k}.jsonl").read_text().splitlines())
        )
        with np.load(base / f"Entradas{k}.npz", allow_pickle=False) as z:
            for tag in ("examen", "replica", "extra"):
                for r, x in zip(
                    [r for r in rows if r["tag"] == tag], z[tag], strict=True
                ):
                    yield k, r, predict(x)


def stats(rows):
    arr = [(r, q) for _, r, q in rows if r["case"] == "llega"]
    valid = [(r, q) for r, q in arr if q["time"] is not None]

    def error(group):
        errs = []
        for r, q in group:
            if q["center"] is not None:
                median = np.median([v for v in q["times"] if v is not None])
                errs.append(
                    np.array([q["time"], median, q["center"], r["neural"]["point"]])
                    - r["T"]
                )
        return len(errs), np.mean(np.abs(errs), axis=0).round(3).tolist()

    confirmed = [(r, q) for r, q in arr if q["confirmed"]]
    return {
        "hands": len({r["seed"] for _, r, q in rows}),
        "files": len(rows),
        "arrived": len(arr),
        "hypotheses": len(valid),
        "confirmed": len(confirmed),
        "stopped": sum(q["confirmed"] and r["case"] == "detenida" for _, r, q in rows),
        "null": sum(q["confirmed"] and r["case"] == "nula" for _, r, q in rows),
        "falseLate": sum(r["T"] < 8 <= q["time"] for r, q in confirmed),
        "falseShort": sum(q["time"] < 8 <= r["T"] for r, q in confirmed),
        "mae": error(valid),
        "mae7_85": error([(r, q) for r, q in valid if 7 <= r["T"] <= 8.5]),
    }


if __name__ == "__main__":
    if sys.argv[1:] == ["--historia"]:
        rows = list(history())
        for k in (502, 508, 514, None):
            print(k, stats([z for z in rows if k is None or z[0] == k]))
    else:
        unittest.main()
