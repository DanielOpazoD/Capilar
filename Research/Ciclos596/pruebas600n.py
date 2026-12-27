"""Integridad y separación de bancos, sin consultar predicciones."""

import json
import os
import unittest
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
from nativo580 import observe580
from observacion576 import features

from nativo600 import ARRIVALS, BANKS, CASES, ROOT, _plan, read, samples


class Native(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(os.environ.get("CAPILAR_CUADROS600", ROOT))
        cls.banks = {}
        for name in BANKS:
            path = cls.root / name
            if not (path / "plan600.json").exists():
                if "CAPILAR_CUADROS600" in os.environ:
                    raise ValueError(f"Falta el banco {name}")
                raise unittest.SkipTest("Generar ambos bancos con cuadros600.sh")
            trials = _plan(path / "camara600", name)
            plan = json.loads((path / "plan600.json").read_bytes())
            cls.banks[name] = (trials, plan, list(samples(name, cls.root)))

    def test_design(self):
        for name, (trials, plan, rows) in self.banks.items():
            start, n = BANKS[name]
            self.assertEqual(len(rows), 12 * n + n // 4)
            self.assertEqual({t[1] for t in rows}, set(range(start, start + n)))
            self.assertEqual(
                Counter(t["kind"] for t in trials),
                {**dict.fromkeys(CASES, n), "copia": n // 4},
            )
            self.assertEqual(sum(t[3] is not None for t in rows), 3 * n)
            self.assertEqual(sum((t[3] or 0) >= 6 for t in rows), 3 * n // 2)
            self.assertEqual(sum((t[3] or 0) >= 7.5 for t in rows), 3 * n // 4)
            self.assertEqual(
                sorted(Counter((t["rest"], t["lamp"]) for t in trials).values()),
                [len(rows) // 4] * 4,
            )
            for tr, entry, r in zip(trials, plan, rows, strict=True):
                self.assertEqual((tr["file"], tr["profile"]), (r[0], r[1]))
                self.assertEqual(entry["id"], r[0])
                self.assertEqual(entry["variante"], tr["kind"])
                self.assertEqual(
                    r[2], "llega" if tr["kind"] in ARRIVALS else tr["kind"]
                )
                self.assertEqual(r[3], tr["d"] if r[2] == "llega" else None)
                if entry["fallo"] is None:
                    self.assertTrue(all(np.isfinite(a).all() for a in r[4:]))
                else:
                    self.assertTrue(all(np.isnan(a[101:]).all() for a in r[4:]))

    def test_pairing(self):
        for name, (trials, _, _) in self.banks.items():
            start, n = BANKS[name]
            strata = Counter()
            for profile in range(start, start + n):
                group = [t for t in trials if t["profile"] == profile]
                for key in ("lamp", "rest", "lag", "releaseUS"):
                    self.assertEqual(len({t[key] for t in group}), 1)
                (d,) = {t["d"] for t in group if t["kind"] != "pendiente"}
                band = sum(d >= x for x in (3, 6, 7.5))
                strata[band, group[0]["lamp"], group[0]["rest"]] += 1
            self.assertEqual(len(strata), 16)
            self.assertEqual(set(strata.values()), {n // 16})

    def test_separation(self):
        prev = set()
        for name, (_, _, rows) in self.banks.items():
            bank = self.root / name / "camara600"
            signatures = {sha256((bank / r[0]).read_bytes()).hexdigest() for r in rows}
            self.assertFalse(prev & signatures)
            self.assertEqual(len(signatures), 12 * BANKS[name][1])
            prev.update(signatures)

    def test_layout(self):
        for name, (_, plan, rows) in self.banks.items():
            for k in ("llega", "mixta", "sombra", "pendiente"):
                entry = next(
                    r for r in plan if r["variante"] == k and r["fallo"] is None
                )
                doc = json.loads(
                    (self.root / name / "camara600" / entry["id"]).read_bytes()
                )
                self.assertFalse(
                    {"kind", "d", "timestamp", "profile", "lag", "rest", "verdad"}
                    & doc.keys()
                )
                z, q, p, err = read(doc, 4000000)
                self.assertIsNone(err)
                self.assertEqual(
                    (z.shape, q.shape, p.shape), ((121, 21, 3), (121, 21), (121, 2))
                )
                short, long, _ = observe580(doc, 4000000)
                np.testing.assert_array_equal(features(z, q, p)[:81], short)
                np.testing.assert_array_equal(features(z, q, p), long)
                for i, j in [(0, 0), (19, 57), (20, 120), (100, 360), (120, 420)]:
                    frame = doc["frames"][j]
                    np.testing.assert_array_equal(
                        z[i], [t["camera"] for t in frame["zones"] + frame["ring"]]
                    )
                    np.testing.assert_array_equal(
                        q[i], doc["auxiliary570"]["samples"][j]["texture"]
                    )

    def test_copies(self):
        for _, plan, rows in self.banks.values():
            for i, r in enumerate(rows):
                if r[2] != "copia":
                    continue
                j = next(
                    k
                    for k, p in enumerate(plan)
                    if p["grupo"] == r[1] and p["variante"] == "llega"
                )
                for a, b in zip(r[4:], rows[j][4:], strict=True):
                    np.testing.assert_array_equal(a, b)

    def test_compensated(self):
        for name, (_, plan, rows) in self.banks.items():
            for entry in plan:
                if entry["variante"] != "mixta":
                    continue
                ref = next(
                    p
                    for p in plan
                    if p["grupo"] == entry["grupo"] and p["variante"] == "llega"
                )
                a, b = [
                    json.loads((self.root / name / "camara600" / p["id"]).read_bytes())
                    for p in (entry, ref)
                ]
                self.assertEqual(a["frames"][:121], b["frames"][:121])
                self.assertNotEqual(a["frames"], b["frames"])
                for u, v in zip(a["frames"], b["frames"], strict=True):
                    if u["ring"] == v["ring"]:
                        continue
                    # El registro se hace sobre el cuadro completo. Si se pierde,
                    # Swift deja sin señal también los testigos de la periferia.
                    self.assertIsNotNone(ref["fallo"])
                    self.assertIsNotNone(entry["fallo"])
                    lost = [frame for frame in (u, v) if "lost" in frame["issues"]]
                    self.assertEqual(len(lost), 1)
                    self.assertEqual(
                        lost[0]["zones"] + lost[0]["ring"], [{"status": "lost"}] * 21
                    )
                    other = v if u is lost[0] else u
                    self.assertTrue(all(r["status"] == "direct" for r in other["ring"]))

    def test_bad_time(self):
        for name, (_, plan, _) in self.banks.items():
            entry = next(r for r in plan if r["fallo"] is None)
            doc = json.loads(
                (self.root / name / "camara600" / entry["id"]).read_bytes()
            )
            for t in (None, 4000001, False):
                z, q, p, err = read(doc, t)
                self.assertIsNotNone(err)
                self.assertTrue(all(np.isnan(a).all() for a in (z, q, p)))

    def test_gap_before_and_after_deadline(self):
        for name, (_, plan, rows) in self.banks.items():
            i = next(i for i, r in enumerate(plan) if r["fallo"] is None)
            data = (self.root / name / "camara600" / rows[i][0]).read_bytes()
            for frame, n in ((210, 0), (390, 101)):
                doc = json.loads(data)
                doc["frames"][frame]["gap"] = True
                doc["gaps"] += 1
                *observed, err = read(doc, 4000000)
                self.assertIsNotNone(err)
                for a, b in zip(rows[i][4:], observed, strict=True):
                    np.testing.assert_array_equal(a[:n], b[:n])
                    self.assertTrue(np.isnan(b[n:]).all())


if __name__ == "__main__":
    unittest.main()
