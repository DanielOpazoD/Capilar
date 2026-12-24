"""Regresiones con observaciones archivadas, sin reconstruir las películas."""

from collections import Counter
from hashlib import sha256
import inspect, json, unittest
from datos483 import HERE
from lector484 import manifest, SEAL
from verificar484 import seal, check
from metricas484 import mark, band, PRIOR, stats
from politica484 import reader, conservative
from revision484 import revised


class Ensayo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = [
            list(map(json.loads, (HERE / f"{n}484.jsonl").read_text().splitlines()))
            for n in ("Evaluacion", "Extra", "Repeticion")
        ]
        for rows in cls.series:
            check(rows)
        cls.rows = sum(cls.series, [])
        cls.v = json.loads((HERE / "Verificacion484.json").read_text())

    def test_sello(self):
        seal()
        self.assertEqual(manifest(), json.loads(SEAL.read_text()))

    def test_manos(self):
        d = json.loads((HERE / "nube/matrices.json").read_text())
        a, b = map(set, d["seeds"].values())
        self.assertEqual((len(a), len(b)), (270, 58))
        self.assertFalse(a & b)
        seen = a | b
        for series, n in zip(self.series, [64, 32, 32], strict=True):
            seeds = Counter(r["seed"] for r in series)
            self.assertEqual(len(seeds), n)
            self.assertEqual(set(seeds.values()), {9})
            self.assertFalse(seen & seeds.keys())
            seen.update(seeds)
            self.assertEqual(sum(band(r) for r in series), n * 9 // 4)
            self.assertEqual(sum(band(r) and r["T"] < 8 for r in series), n * 9 // 8)
            for seed in seeds:
                c = Counter((r["crf"], r["case"]) for r in series if r["seed"] == seed)
                self.assertEqual(len(c), 9)
        self.assertEqual(len(set(r["key"] for r in self.rows)), 1152)

    def test_duplicados(self):
        seen = {}
        for r in self.rows:
            pred = [r[k] for k in ("484", "484R", "478R")]
            self.assertEqual(seen.setdefault(r["sha"], pred), pred)
        self.assertLessEqual(len(seen), 1148)

    def test_sin_etiquetas_ni_hermanos(self):
        for r in self.rows:
            view = {
                k: r[k]
                for k in [
                    "valid",
                    "origin",
                    "478R",
                    "trajectory",
                    "recenter",
                    "deep",
                    "long",
                    "gapEnd",
                    "gap8",
                    "slopeEnd",
                    "opt",
                    "boundary",
                    "occlusion",
                ]
            }
            for fn, m in [(reader, "484"), (conservative, "484S"), (revised, "484R")]:
                self.assertEqual(fn(view)[0], r[m])

    def test_tiempo_y_lado(self):
        for r in self.rows:
            for m in ["484", "484S", "484R"]:
                a = r[m]
                if not a:
                    continue
                self.assertTrue(r["valid"])
                self.assertLessEqual(a["at"] - r["origin"], 9.900001)
                self.assertIn(a["side"], [-1, 1])
                if a["side"] == 1:
                    self.assertIsNone(a["t"])
                else:
                    self.assertTrue(0 < a["t"] < 8)
            if r["484S"]:
                self.assertEqual(r["484S"]["side"], r["478R"]["side"])
            if r["484R"] and r["484R"]["side"] == 1:
                self.assertEqual(r["484R"], r["478R"])
            if r["484"] and not r["478R"]:
                self.assertIn(
                    r["recenter"]["reason"],
                    ("mismo centro", "transporte local", "nuevo registro"),
                )

    def test_bordes(self):
        out = dict(at=9.9, side=-1, t=7.0)
        self.assertTrue(band(dict(T=7.5)) and band(dict(T=8.5)))
        self.assertFalse(band(dict(T=8.5001)))
        for t, key in [(7.5, "point"), (8.0, "wrong"), (8.5, "wrong"), (None, "fp")]:
            value = mark(dict(start=0, T=t, case="detenida"), out)
            self.assertTrue(value[key])
            self.assertFalse(value["hit"])
        self.assertTrue(
            mark(dict(T=8.0, start=0), dict(side=1, t=None, at=8.0))["correctLong"]
        )
        self.assertTrue(
            mark(dict(T=8.0, start=0), dict(side=1, t=None, at=7.99))["early"]
        )

    def test_seguridad_por_archivo(self):
        for key, series in zip(
            ["retrospectiva", "extra", "repeticion", "conjunto"],
            [*self.series, self.series[1] + self.series[2]],
            strict=True,
        ):
            for m in ["484", "484R"]:
                for ref in PRIOR:
                    x = self.v[key]["safety"][m][ref]
                    self.assertEqual(x, stats(series, m, ref))
                    for k in ("fp", "wrong"):
                        pairs = sum(
                            mark(r, r[m])[k] > mark(r, r[ref])[k] for r in series
                        )
                        self.assertEqual(x["new_" + k], pairs)
                    if m == "484R" and ref == "478R":
                        # Un fallo debe hacerse visible incluso si se compensa en el total.
                        self.assertEqual(
                            x["fp"],
                            self.v[key]["total"][ref]["fp"]
                            + x["new_fp"]
                            - x["lost_fp"],
                        )
            self.assertEqual(
                self.v[key]["banda"]["484R"],
                stats([r for r in series if band(r)], "484R", "478R"),
            )

    def test_adaptador(self):
        import lector484, lector484r

        def prefix(mod):
            return (
                inspect.getsource(mod.analyze)
                .split("result, reason = politica484.reader(r)")[0]
                .strip()
            )

        self.assertEqual(prefix(lector484), prefix(lector484r))
        for name in ["Paridad484", "Paridad484R"]:
            p = json.loads((HERE / (name + ".json")).read_text())
            self.assertGreaterEqual(p["tested"], 18)
            self.assertLess(
                max([p.get("maximum") or 0] + [r.get("error", 0) for r in p["cases"]]),
                1e-4,
            )

    def test_procedencia(self):
        proof = json.loads((HERE / "Sello484.json").read_text())
        for f, v in proof.items():
            self.assertEqual(sha256((HERE / f).read_bytes()).hexdigest(), v)
        self.assertFalse(reader(dict(valid=False))[0])
        self.assertFalse(revised(dict(valid=False))[0])


if __name__ == "__main__":
    unittest.main()
