"""Pruebas de entradas de 627. No abren predicciones ni calculan rendimiento."""

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from adversario618 import adapt
from banco618 import BANKS as PLAN618
from banco619 import PLANS
from banco621 import PLAN as PLAN621
from confirmar612 import CONFIRM
from datos602 import BLOCKS, generate
from generar612 import BANKS as FIRST
from repetir607 import TRIALS
from resistencia612 import EXTRA

from banco627 import BANKS, PLAN, WORK, cache616, check_blocks, labels, transform


class Banco(unittest.TestCase):
    def test_separacion(self):
        previous = set()
        for plan in (
            BLOCKS,
            TRIALS,
            FIRST,
            CONFIRM,
            EXTRA,
            PLAN618,
            *PLANS.values(),
            PLAN621,
        ):
            for start, count, *_ in plan.values():
                previous.update(range(start, start + count))
        # Simulaciones adicionales de 607/610 y entrenamiento de 615 y 624.
        for start in (6100000, 6300000, 6305000, 6310000):
            previous.update(range(start, start + 4096))
        for origin in (6700000, 8000000):
            for index in range(4):
                # La ablación y su comparador reciben las mismas entradas.
                start = origin + max(index - 1, 0) * 7000
                previous.update(range(start, start + 6144))
        previous.update(range(83000, 83080))
        previous.update(range(8250000, 8250128))
        held = set()
        for start, count, _ in BANKS.values():
            current = set(range(start, start + count))
            self.assertTrue(current.isdisjoint(previous | held))
            held.update(current)
        self.assertEqual(len(held), 3968)
        self.assertEqual(PLAN["luz627"], PLAN["tono627"])

    def test_transformacion_por_familia(self):
        seed = 8980123
        z = np.random.default_rng(seed).normal(size=(16, 121, 21, 3)).astype("f")
        saved = z.copy()
        out = transform(z, seed, 2)
        np.testing.assert_array_equal(z, saved)
        for i in range(2):
            sel = slice(i * 8, (i + 1) * 8)
            expected = adapt(z[sel], seed + i).astype("f")
            np.testing.assert_array_equal(out[sel], expected)
        with self.assertRaises(ValueError):
            transform(z[:-1], seed, 2)

    def test_incompletos(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "general627.json").write_text(json.dumps([]))
            with self.assertRaises(ValueError):
                labels("general627", root)
            with self.assertRaises(ValueError):
                check_blocks("general627", root)

    def test_destino_local_y_restauracion(self):
        prior = Path("origen")
        called = []

        def infer(name):
            called.append((name, stub.WORK))
            raise RuntimeError("Interrupción simulada")

        stub = SimpleNamespace(WORK=prior, FIT=(), CHECK=(), infer=infer)
        with patch.dict(sys.modules, {"inferir616": stub}):
            with self.assertRaises(RuntimeError):
                cache616("general627")
            self.assertEqual(stub.WORK, prior)
            with self.assertRaises(ValueError):
                cache616("central618")
        self.assertEqual(called, [("general627", WORK)])
        self.assertEqual(WORK.name, "ciclos623")


@unittest.skipUnless(
    all((WORK / f"{name}.json").exists() for name in PLAN), "Faltan raws"
)
class Entradas(unittest.TestCase):
    def test_orden_y_tamano(self):
        unique = set()
        for name in PLAN:
            rows = labels(name)
            check_blocks(name, WORK)
            if name in BANKS:
                ids = {r["id"] for r in rows}
                self.assertTrue(unique.isdisjoint(ids))
                unique.update(ids)
        self.assertEqual(len(unique), 31744)
        self.assertEqual(labels("luz627"), labels("tono627"))

    def test_reproducir_inicio_de_cada_bloque(self):
        for name, (start, count, kind) in BANKS.items():
            rows = labels(name)
            for offset in range(0, count, 128):
                expected, original = generate((kind, start + offset))
                self.assertEqual(rows[offset * 8 : offset * 8 + 8], expected)
                with np.load(WORK / name / f"raw{offset:05}.npz") as raw:
                    self.assertEqual(set(raw.files), {"z", "q", "pos"})
                    for key, x in original.items():
                        np.testing.assert_array_equal(raw[key][:8], x)

    def test_emparejamiento(self):
        start, count, _ = PLAN["luz627"]
        for offset in range(0, count, 128):
            path = f"raw{offset:05}.npz"
            with (
                np.load(WORK / "luz627" / path) as a,
                np.load(WORK / "tono627" / path) as b,
            ):
                self.assertEqual(set(a.files), {"z", "q", "pos"})
                self.assertEqual(set(a.files), set(b.files))
                for field in ("q", "pos"):
                    np.testing.assert_array_equal(a[field], b[field])
                z, tone = a["z"], b["z"]
                np.testing.assert_array_equal(tone[:, :21], z[:, :21])
                self.assertTrue(np.isfinite(tone).all())
                self.assertTrue(np.any(z != tone, axis=(1, 2, 3)).all())
                for i in range(128):
                    sel = slice(i * 8, (i + 1) * 8)
                    expected = adapt(z[sel], start + offset + i).astype("f")
                    np.testing.assert_array_equal(tone[sel], expected)

    def test_copias(self):
        for path in (WORK / "par627").glob("raw*.npz"):
            with np.load(path) as raw:
                self.assertEqual(set(raw.files), {"z", "q", "pos"})
                for x in raw.values():
                    np.testing.assert_array_equal(x[::8], x[3::8])


if __name__ == "__main__":
    unittest.main()
