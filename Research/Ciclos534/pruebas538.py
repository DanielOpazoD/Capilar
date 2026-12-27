import unittest
from hashlib import sha256
import json
import numpy as np
from rutas538 import HERE
from inferir537 import predict
from sellar538 import verify
from lector538 import single, limits
from decision538 import decide


class Tests(unittest.TestCase):
    def test_sources(self):
        verify()
        card = json.loads((HERE / "nube/Nube.json").read_text())
        self.assertTrue(card["verified"])
        self.assertEqual(card["gpu"], {"NVIDIA L4": 4})
        for name, path in [
            ("model", "train537.py"),
            ("program", "nube/entrenar537.py"),
        ]:
            self.assertEqual(
                card["sources"][name], sha256((HERE / path).read_bytes()).hexdigest()
            )
        for i in range(16):
            a = json.loads((HERE / f"nube/pesos/color{i}.json").read_text())
            for k, v in card["sources"].items():
                self.assertEqual(a[k], v)
        for line in (HERE / "Hipotesis538.sha256").read_text().splitlines():
            h, p = line.split()
            self.assertEqual(h, sha256((HERE / p).read_bytes()).hexdigest())

    def test_partitions(self):
        s = json.loads((HERE / "nube/matrices.json").read_text())["seeds"]
        groups = [
            set(s["entrena"]),
            set(s["verifica"]),
            {31077001 + 1000 * j + i for i in range(24) for j in range(4)},
        ]
        for f in ("Examen538.npz", "Replica538.npz"):
            with np.load(HERE / f) as z:
                m = json.loads(str(z["meta"]))
                self.assertTrue(np.isfinite(z["x"]).all())
                groups.append({v["seed"] for v in m})
                for i in range(0, len(m), 9):
                    a = m[i : i + 9]
                    self.assertEqual(
                        len({(v["seed"], v["pre"], v["post"]) for v in a}), 1
                    )
                    self.assertEqual([v["crf"] for v in a], [0, 18, 28] * 3)
        self.assertEqual(list(map(len, groups)), [144, 24, 96, 72, 64])
        self.assertEqual(len(set.union(*groups)), 400)

    def test_causality(self):
        with np.load(HERE / "Examen538.npz") as z:
            x = z["x"][[18, 20, 270, 405]]
        for end in [24, 54, 84]:
            a = x.copy()
            a[:, end:] = 0
            np.testing.assert_allclose(
                predict(x)[:, :, :end], predict(a)[:, :, :end], atol=1e-6
            )

    def test_readings(self):
        with np.load(HERE / "Examen538.npz") as z:
            xs = z["x"]
            meta = json.loads(str(z["meta"]))
        cases = json.loads((HERE / "Paridad538.json").read_text())
        for c in cases:
            i = c["index"]
            r = meta[i]
            a = xs[i].copy()
            end = r["post"] if c["window"] == "corto" else float(c["window"])
            a[a[:, 140] > end + r["pre"] - r["onset"] + 1e-5] = 0
            v = single(a, r, predict(a[None])[0])
            self.assertAlmostEqual(
                decide(v, limits())["sensible"], c["sensitive"], places=4
            )
