"""Integridad de la reserva y comparación de la lectura aislada con la de lote."""

import json
import unittest
from collections import Counter

import numpy as np
from confirmar612 import CONFIRM
from datos602 import BLOCKS
from decision611 import decide
from evaluar612 import load
from generar612 import BANKS as FIRST
from lector612 import analyze, predict
from repetir607 import TRIALS
from resistencia612 import EXTRA

from banco618 import BANKS, WORK

READY = all((WORK / f"{k}_612R.npy").is_file() for k in BANKS)


class Partition(unittest.TestCase):
    def test_new_seeds(self):
        old = set(range(60000, 62500))
        for begin in (6300000, 6305000, 6310000):
            old.update(range(begin, begin + 4096))
        for start, count in [*BLOCKS.values(), *TRIALS.values(), (6100000, 4096)]:
            old.update(range(start, start + count))
        for start, count, _ in [*FIRST.values(), *EXTRA.values(), *CONFIRM.values()]:
            old.update(range(start, start + count))
        new = set()
        for start, count, _ in BANKS.values():
            ids = set(range(start, start + count))
            self.assertFalse(ids & (old | new))
            new.update(ids)
        self.assertEqual(len(new), 3584)

    def test_distribution(self):
        from datos602 import generate

        for seed, _, kind in BANKS.values():
            if kind == "swift":
                continue
            rows, obs = generate((kind, seed))
            self.assertEqual(sum(r["caso"] == "llega" for r in rows), 1)
            self.assertEqual(sum(r["caso"] == "pendiente" for r in rows), 1)
            self.assertEqual(set(obs), {"z", "q", "pos"})
            self.assertEqual(obs["z"].shape, (8, 121, 21, 3))
            if kind == "copias":
                for a in obs.values():
                    np.testing.assert_array_equal(a[0], a[3])


@unittest.skipUnless(
    READY, "Se requieren los cuatro bancos y el lector de referencia 612R"
)
class Replication(unittest.TestCase):
    def test_full_bank(self):
        counts = Counter()
        identifiers = set()
        for key in BANKS:
            rows, d, _ = load(WORK, key, "612R", plan=BANKS)
            self.assertEqual(len(d), len(rows))
            self.assertFalse(identifiers.intersection(row["id"] for row in rows))
            identifiers.update(row["id"] for row in rows)
            counts.update(r["caso"] for r in rows)
            with (
                np.load(WORK / f"{key}_607.npz") as a,
                np.load(WORK / f"{key}_indicadores.npz") as f,
            ):
                np.testing.assert_allclose(
                    d,
                    decide(a["t"], a["score"], a["valid"], dict(f), "612R"),
                    equal_nan=True,
                )
                self.assertFalse(np.isfinite(d[~a["valid"]]).any())
            failures = np.array([bool(r.get("fallo")) for r in rows])
            self.assertFalse(np.isfinite(d[failures]).any())
        self.assertEqual(len(identifiers), 29216)
        self.assertEqual(counts["llega"], 3840)
        self.assertEqual(counts["pendiente"], 3584)
        self.assertEqual(counts["copia"], 416)

    def test_single_shot(self):
        for key in BANKS:
            if key == "swift618":
                continue
            d = np.load(WORK / f"{key}_612R.npy")
            with np.load(WORK / key / "raw00000.npz") as data:
                z, q, p = (data[k] for k in ("z", "q", "pos"))
            batch = d[: len(z)]
            for i in np.r_[
                np.flatnonzero(np.isfinite(batch))[:3],
                np.flatnonzero(~np.isfinite(batch))[:3],
            ]:
                t = predict(z[i], q[i], p[i], "612R")[0]
                if np.isfinite(batch[i]):
                    self.assertAlmostEqual(t, batch[i], delta=0.002)
                else:
                    self.assertIsNone(t)

    def test_camera_exports(self):
        rows = json.loads((WORK / "swift618.json").read_text())
        d = np.load(WORK / "swift618_612R.npy")
        for mask in (np.isfinite(d), np.isnan(d), [bool(r.get("fallo")) for r in rows]):
            for i in np.flatnonzero(mask)[:4]:
                doc = json.loads(
                    (WORK / "swift618/camara600" / rows[i]["id"]).read_bytes()
                )
                t = analyze(doc, 4_000_000, "612R")["T90_s"]
                if np.isfinite(d[i]):
                    self.assertAlmostEqual(t, d[i], delta=0.002)
                else:
                    self.assertIsNone(t)

    def test_raw_copies(self):
        for raw in sorted((WORK / "par618").glob("raw*.npz")):
            with np.load(raw) as data:
                self.assertEqual(set(data.files), {"z", "q", "pos"})
                for x in data.values():
                    np.testing.assert_array_equal(x[::8], x[3::8])


if __name__ == "__main__":
    unittest.main()
