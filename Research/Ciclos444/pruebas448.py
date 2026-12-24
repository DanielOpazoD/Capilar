import json
from hashlib import sha256
import unittest
import numpy as np

from lector448 import HERE, manifest, SEAL
from politica448 import reader
from metricas448 import mark, summary
from umbrales445 import at_level, individual


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(s)
            for s in (HERE / "Evaluacion448.jsonl").read_text().splitlines()
        ]
        cls.opened = [r for r in cls.rows if r["448"] and not r["442"]]

    def test_nula(self):
        self.assertIsNone(at_level(None, 60))
        self.assertIsNone(at_level([0, 0.885, 0.895], 90))
        self.assertEqual(at_level([0, 0.885, 0.895], 88.5), 1 / 30)

    def test_censor(self):
        r = individual([(np.linspace(0, 0.91, 301), 9), (np.linspace(0, 0.90, 301), 9)])
        self.assertEqual(r["sweep"][-1]["n"], 0)
        self.assertLessEqual(r["minimizer"], 90)
        self.assertEqual(len(r["omitted"]), 2)

    def test_boundary(self):
        r = {"start": 1, "T": 7}
        self.assertEqual(mark(r, dict(at=8, t=7.5, side=-1))["hit"], 0)
        self.assertEqual(mark(r, dict(at=7.9, t=7, side=-1))["fp"], 1)
        self.assertEqual(
            mark(dict(r, T=8), dict(at=9, t=None, side=1))["correctLong"], 1
        )
        self.assertEqual(mark(dict(r, T=8), dict(at=9, t=7.9, side=-1))["wrong"], 1)

    def test_seal(self):
        self.assertEqual(manifest(), json.loads(SEAL.read_text()))

    def test_labels_do_not_affect_predictions(self):
        for r in self.rows:
            x = dict(r, final=r["442"])
            original = reader(x)
            self.assertEqual(original, (r["448"], r["reason"]))
            self.assertEqual(
                original,
                reader(
                    dict(
                        x,
                        obs=None,
                        T=-1,
                        seed=None,
                        neighbor=not x["neighbor"],
                        case=None,
                        limit=None,
                        crf=17,
                        start=-50,
                    )
                ),
            )

    def test_veto(self):
        self.assertTrue(self.opened)
        for x in self.opened:
            for override in [
                dict(valid=0),
                dict(quality=0),
                dict(lost434=1),
                dict(net=dict(x["net"], gain=0.01)),
                dict(median=8),
                dict(time435=12),
            ]:
                self.assertIsNone(reader(dict(x, final=None, **override))[0])

    def test_source(self):
        d = HERE / "nube"
        info = json.loads((d / "Nube.json").read_text())
        self.assertTrue(info["verified"])
        for key, path in [
            ("program", d / "entrenar448.py"),
            ("model", HERE / "train448.py"),
        ]:
            self.assertEqual(
                info["sources"][key], sha256(path.read_bytes()).hexdigest()
            )
        self.assertEqual(
            info["sources"]["input"],
            json.loads((d / "matrices.json").read_text())["input"],
        )
        steps = 0
        for i in range(16):
            p = d / "pesos" / f"color{i}.json"
            card = json.loads(p.read_text())
            self.assertEqual(card["index"], i)
            self.assertEqual(card["fold"], i % 4)
            self.assertEqual(card["arm"], i // 4)
            for name, value in info["sources"].items():
                self.assertEqual(card[name], value)
            self.assertEqual(
                card["sha256"], sha256(p.with_suffix(".npz").read_bytes()).hexdigest()
            )
            steps += card["steps"]
        self.assertEqual(steps, info["steps"])

    def test_complete(self):
        self.assertEqual(len(self.rows), 384)
        self.assertEqual(len(set(r["key"] for r in self.rows)), 384)
        self.assertEqual(len(set(r["seed"] for r in self.rows)), 64)
        self.assertEqual(
            summary(self.rows, "448"),
            json.loads((HERE / "Resultados448.json").read_text())["total"]["448"],
        )

    def test_batch(self):
        import torch
        import inferir448

        torch.set_num_threads(1)
        x = np.random.default_rng(448).normal(size=(2, 38, 124)).astype("f")
        a = inferir448.predict(x)[0]
        b = inferir448.predict(x[:1])[0]
        np.testing.assert_allclose(list(a.values()), list(b.values()), atol=1e-5)
        with self.assertRaises(ValueError):
            inferir448.predict(x[:, :37])
        with self.assertRaises(ValueError):
            inferir448.predict(x * np.nan)
