"""Pruebas locales. No generan datos ni alteran el ajuste, los pesos o la referencia."""

import csv
import json
import unittest

import numpy as np
import torch

from banco66 import seeds
from capas66 import HERE, NAMES, OUT, ROOT, sha
from evaluar66 import DEV, TEST, manifest
from inferir66 import WEIGHTS, infer, load
from inicio66 import risk
from veto66 import evidence, intercept


def read(name):
    return json.loads((HERE / name).read_text())


config = read("Politica.json")
policy = config["policy"]
report = read("Resultados.json")


class Pruebas(unittest.TestCase):
    def test_firmas_y_manos(self):
        self.assertEqual(config["sources"], manifest())
        self.assertEqual(policy, report["policy"])
        self.assertEqual(config["development"]["names"], list(DEV))
        self.assertTrue(set(DEV).isdisjoint(TEST))
        profiles = read("Entrenamiento.json")
        self.assertEqual(len(profiles), 3)
        for i, card in enumerate(profiles):
            self.assertEqual(card["index"], i)
            self.assertEqual(card["sha256"], sha(WEIGHTS / f"capas{i}.npz"))
            self.assertEqual(card["program"], sha(HERE / "entrenar66.py"))
            self.assertEqual(card["model"], sha(HERE / "red66.py"))
            self.assertEqual(
                card["selected"], min(card["history"], key=lambda a: a["verification"])["step"]
            )
        hands = set()
        for k, info in report["sets"].items():
            ids = set(seeds(k))
            self.assertTrue(ids.isdisjoint(hands))
            hands.update(ids)
            self.assertEqual(len(ids), info["hands"])
        self.assertEqual(len(hands), report["uniqueHands"])
        self.assertEqual(len(hands), 768)
        self.assertEqual(sum(a["files"] for a in report["sets"].values()), 3456)
        self.assertEqual(report["uniqueFilms"], 3456)

    def test_invariancia_y_forma(self):
        torch.set_num_threads(2)
        rng = np.random.default_rng(66014)
        x = rng.integers(0, 256, (1, 11, 80, 48, 3), dtype=np.uint8)
        disturbed = x.copy()
        disturbed[:, 6:] = 255 - x[:, 6:]
        for k in range(3):
            net = load(k, "cpu")
            m, q = infer(net, x)
            self.assertEqual(m.shape, (1, 11, len(NAMES), 40, 24))
            for v in (m, q):
                self.assertTrue(np.isfinite(v).all())
                self.assertTrue((v >= 0).all() and (v <= 1).all())
            for altered in (disturbed, x[:, :6]):
                for orig, now in zip((m, q), infer(net, altered), strict=True):
                    np.testing.assert_allclose(orig[:, :6], now[:, :6], atol=1.0e-4, rtol=0)
            event = {"at": 1.25, "onset": 0.25, "t90": 0.7}
            t = np.arange(11) / 4
            before = evidence(m[0], q[0], t, event)
            m[:, 6:] = np.nan
            q[:, 6:] = np.nan
            self.assertEqual(before, evidence(m[0], q[0], t, event))

    def test_regla_solo_retira(self):
        key = policy["feature"]
        cut = policy["above"]
        event = {"onset": 4.0, "t90": 2.7, "at": 7.5}
        for x in [cut, *np.linspace(0.0, 1.0, 1001)]:
            self.assertIsNone(intercept(None, {key: x}, policy))
            self.assertIs(intercept(event, {key: x}, policy), None if x > cut else event)
        with self.assertRaises(ValueError):
            intercept(event, {key: float("nan")}, policy)

    def test_inicio_cubierto(self):
        mask = np.zeros((4, 3, 40, 24))
        mask[0, :2, 0, :20] = 0.5
        mask[1, 0] = 1
        mask[2, :, 0, :19] = 1
        mask[3, 1:] = 1
        np.testing.assert_array_equal(risk(mask), [True, False, False, False])
        for name in TEST:
            entry = report["initialContact"][name]
            self.assertEqual(entry["missed"] + entry["falseWarnings"], 0)
            self.assertGreater(entry["static"]["pressedDice"], 0.95)
            self.assertLess(entry["cropped"]["pressedDice"], 0.05)

    def test_prefijos(self):
        r = report["networkPrefixes"]
        self.assertEqual(r["clips"], 200)
        self.assertLess(max(*r["changed"], *r["short"]), 1.0e-4)
        for k, n in [("renderPrefixes", 200), ("abstentions", 48)]:
            r = report[k]
            self.assertEqual(r["clips"], n)
            self.assertEqual(r["changedFrames"], 0)
            self.assertEqual(r["changes"], [])

    def test_resumen(self):
        self.assertFalse(report["recommend"])
        for name, fp, valid, hit in [
            ("examen", [11, 8], [53, 53], [37, 37]),
            ("camara", [4, 4], [154, 153], [98, 97]),
        ]:
            r = report[name]["reader"]
            self.assertEqual(r["pass"], name == "examen")
            for k, expect in [("fp", fp), ("valid", valid), ("hit", hit), ("early", [0, 0])]:
                self.assertEqual([r["total"][arm][k] for arm in ["base", "red"]], expect)
            for channel in NAMES:
                v = report[name]["maps"]["conjunto"]["channels"][channel]
                self.assertGreaterEqual(v["dice"], 0.0)
                self.assertLessEqual(v["dice"], 1.0)

    @unittest.skipUnless(
        all((OUT / (k + ".csv")).exists() for k in DEV + TEST),
        "Se necesitan las cuatro tablas de la entrega",
    )
    def test_cada_evento(self):
        all_files = set()
        for name in DEV + TEST:
            with (OUT / (name + ".csv")).open(encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), report["sets"][name]["files"])
            totals = report[name]["reader"]["total"]
            for group in ["base", "red"]:
                for k in ("fp", "early", "hit", "valid"):
                    self.assertEqual(sum(r[group + "_" + k] == "True" for r in rows), totals[group][k])
            for r in rows:
                self.assertNotIn(r["sha"], all_files)
                all_files.add(r["sha"])
                self.assertIn(int(r["seed"]), seeds(name))
                held = r["held"] == "True"
                self.assertEqual(held, bool(r["risk"]) and float(r["risk"]) > policy["above"])
                for k in ("seconds", "error", "valid", "fp", "early", "hit"):
                    empty = "" if k in ("seconds", "error") else "False"
                    self.assertEqual(r["red_" + k], empty if held else r["base_" + k])
        self.assertEqual(len(all_files), 2880)

    @unittest.skipUnless(
        all((ROOT / (k + "-base.json")).exists() for k in DEV + TEST),
        "Se necesita la lectura anterior local",
    )
    def test_tiempos(self):
        count = 0
        for name in DEV + TEST:
            before = json.loads((ROOT / (name + "-base.json")).read_text())
            after = json.loads((ROOT / (name + "-lecturas.json")).read_text())
            for e, r in zip(before, after, strict=True):
                self.assertEqual(e["key"], r["key"])
                if r["red"]["seconds"] is not None:
                    self.assertEqual(
                        (e["event"]["at"], e["event"]["onset"], e["event"]["t90"]),
                        (r["at"], r["onset"], r["red"]["seconds"]),
                    )
                    count += 1
        self.assertEqual(count, sum(report[k]["reader"]["identical"] for k in DEV + TEST))


if __name__ == "__main__":
    unittest.main(verbosity=2)
