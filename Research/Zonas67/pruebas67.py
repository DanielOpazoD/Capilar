"""Regresión del lector 67. Los ensayos sobre MP4 se habilitan al reconstruir el banco privado."""

import unittest

import cv2 as cv
import numpy as np
import torch

from banco67 import HERE, ROOT, decode, samples, sha
from estabilidad67 import protect, vote
from evaluar67 import metrics
from inferir67 import load, run
from lector67 import Lector67
from registro67 import register
from relevo67 import POLICY, apply, manifest, read, reader
from trayectoria67 import clock

EXAMS = ("examen", "camara", "replica")
RULE = read(POLICY)["rule"]
REPORT = read(HERE / "Resultados.json")


class Policy(unittest.TestCase):
    def test_files(self):
        self.assertEqual(manifest(), read(POLICY)["sources"])
        jobs = read(HERE / "Entrenamiento.json")
        self.assertEqual([j["index"] for j in jobs], [0, 1, 2])
        for j in jobs:
            self.assertEqual(j["program"], sha(HERE / "entrenar67.py"))
            self.assertEqual(j["model"], sha(HERE / "red67.py"))
            self.assertEqual(j["sha256"], sha(HERE / "pesos" / f"zonas{j['index']}.npz"))

    def test_never_changes_time(self):
        p = dict(ready=True, scores={RULE["method"]: 1.0}, t=7.0, at=12.5, start=3.0)
        self.assertEqual(
            protect(p, [p, p, p, dict(p, t=7.5, at=12.75)], RULE), dict(t90=7.0, at=12.75, onset=3.0)
        )
        for bad in [
            None,
            dict(p, ready=False),
            dict(p, scores={RULE["method"]: RULE["above"]}),
            dict(p, t=6.499),
        ]:
            self.assertIsNone(protect(p, [p, p, bad, p], RULE))
        self.assertIsNone(protect(None, [p] * 4, RULE))
        first = dict(t90=3.0, at=8.0, onset=4.0)
        self.assertIs(apply(first, p, RULE), first)

    def test_causal_cpu(self):
        rng = np.random.default_rng(6806)
        x = rng.integers(0, 256, (1, 12, 80, 48, 3), dtype="u1")
        nets = [load(i, "cpu") for i in range(3)]
        full = run(nets, x)
        x[:, 8:] = 255 - x[:, 8:]
        for edit in (x, x[:, :8]):
            for a, b in zip(full, run(nets, edit), strict=True):
                np.testing.assert_allclose(a[:, :, :8], b[:, :, :8], atol=1e-4, rtol=0.0)

    def test_incomplete_input(self):
        engine = Lector67()
        prior = dict(t90=2.0, onset=3.0, at=7.0)
        self.assertIs(engine.medir(None, None, previo=prior), prior)
        x = np.zeros((56, 80, 48, 3), np.uint8)
        t = np.arange(len(x)) / 4
        self.assertIsNone(engine.medir(x[:28], t[:28], previo=None))
        with self.assertRaises(ValueError):
            engine.medir(x, t[:-1], previo=None)
        for bad in [np.nan, 0.0, 5.0, 2.9]:
            ts = t.copy()
            ts[10] = bad
            self.assertIsNone(engine.medir(x, ts, previo=None))

    def test_optical_audit(self):
        a = REPORT["opticalAudit"]
        self.assertEqual(a, read(HERE / "Contraste.json"))
        self.assertEqual(a["anclado"]["total"], REPORT["groups"]["all"]["total"]["zonas"])
        for mode in ("red", "fijo"):
            self.assertTrue(set(a[mode]["keys"]) < set(a["anclado"]["keys"]))
        self.assertEqual(a["anclado"]["diagnostic"]["giro"]["confirmed"], 0)
        self.assertEqual(a["simulador"]["diagnostic"]["giro"]["confirmed"], 0)
        replay = read(HERE / "Reproduccion.json")
        self.assertEqual(REPORT["replay"], replay)
        self.assertEqual(replay["videos"], 2304)
        self.assertEqual(replay["differences"], [])
        self.assertLess(replay["maxDelta"], 0.001)

    def test_protected(self):
        a = REPORT["groups"]["all"]
        self.assertEqual(a["twins"]["maxPre"], 0.0)
        self.assertEqual(a["twins"]["n"], 384)
        self.assertLess(a["track"]["e"]["mean"], a["track"]["still"]["mean"])
        self.assertLess(a["track"]["late"]["mean"], a["track"]["rawLate"]["mean"])
        self.assertEqual(REPORT["network"]["n"], 160)
        self.assertLess(REPORT["network"]["truncated"], 0.001)
        self.assertEqual(REPORT["network"]["disturbed"], 0.0)
        self.assertTrue(REPORT["passed"])
        self.assertEqual([v["fp"] for v in REPORT["perturbations"]], [0, 0, 0, 0])
        for name in EXAMS:
            g = REPORT["groups"][name]
            self.assertTrue(g["pass"])
            self.assertEqual(g["uncertainty"]["handsNewErrors"], 0)
            self.assertLess(g["slow"]["zonas"]["mae"], g["slow"]["base"]["mae"])


@unittest.skipUnless((ROOT / "replica-conservadas.json").exists(), "Requiere el banco local completo")
class Movies(unittest.TestCase):
    def test_disjoint(self):
        hands = set()
        clips = set()
        for name, info in REPORT["sets"].items():
            rows = read(ROOT / f"{name}.json")
            ids = {r["seed"] for r in rows}
            self.assertFalse(hands & ids)
            hands.update(ids)
            self.assertEqual(len(ids), info["hands"])
            for r in rows:
                self.assertNotIn(r["sha"], clips)
                clips.add(r["sha"])
        self.assertEqual((len(hands), len(clips)), (1520, 7968))

    def test_all_decisions(self):
        rows = []
        for name in EXAMS:
            rr = read(ROOT / f"{name}-conservadas.json")
            base = read(ROOT / f"{name}-base.json")
            for r, b in zip(rr, base, strict=True):
                self.assertEqual(r["key"], b["key"])
                event = b["event"]
                for k in ("base", "zonas"):
                    m = r[k]
                    emit = m["seconds"] is not None
                    self.assertFalse(m["early"])
                    self.assertEqual(m["fp"], emit and r["T"] is None)
                    if emit and r["T"] is not None:
                        at = r["at"] if k == "zonas" else r["priorAt"]
                        self.assertGreaterEqual(at + 1e-6, r["start"] + r["T"])
                        self.assertEqual(m["hit"], abs(m["seconds"] - r["T"]) < 0.5)
                self.assertEqual(r["base"]["fp"], r["zonas"]["fp"])
                if event is not None:
                    self.assertEqual(r["base"], r["zonas"])
                    self.assertEqual(
                        (r["zonas"]["seconds"], r["onset"], r["at"]),
                        (event["t90"], event["onset"], event["at"]),
                    )
                elif r["zonas"]["seconds"] is not None:
                    self.assertTrue(r["new"] and r["zonas"]["hit"] and r["case"] == "lento")
                    self.assertLessEqual(r["at"] - r["start"], 10.0)
            rows.extend(rr)
        self.assertEqual(len(rows), 2304)
        self.assertEqual(sum(r["new"] for r in rows), 5)
        for k in ("base", "first", "zonas"):
            self.assertEqual(metrics(rows, k), REPORT["groups"]["all"]["total"][k])

    def test_replay_until_decision(self):
        # Decodificar directamente el MP4 hasta el último fotograma usado. Sin cachés ni etiquetas.
        nets = [load(i) for i in range(3)]
        data = reader()
        checked = 0
        for name in EXAMS:
            for row in read(ROOT / f"{name}-conservadas.json"):
                if not row["new"]:
                    continue
                with self.subTest(key=row["key"]):
                    path = ROOT / name / "clips" / (row["key"] + ".mp4")
                    self.assertEqual(sha(path), row["sha"])
                    fps = row["fps"]
                    ii = samples(fps, int(round(row["at"] * fps)) + 1)
                    x = decode(path, ii)
                    t = clock(len(x), fps)
                    self.assertAlmostEqual(t[-1], row["at"], places=6)
                    z, q = run(nets, x[None])
                    args = (x, z[0], q[0], t)
                    xy, _ = register(*args)
                    central, *others = vote(args, xy, 0.0, data)
                    e = protect(central, others, RULE)
                    self.assertIsNotNone(e)
                    self.assertAlmostEqual(e["at"], row["at"], places=6)
                    self.assertLess(abs(e["t90"] - row["zonas"]["seconds"]), 0.001)
                    self.assertLess(abs(e["t90"] - row["T"]), 0.5)
                    # Al quitar la última muestra falta la ventana más tardía.
                    short = (x[:-1], z[0, :, :-1], q[0, :, :-1], t[:-1])
                    a, *b = vote(short, xy[:-1], 0.0, data)
                    self.assertIsNone(protect(a, b, RULE))
                    checked += 1
        self.assertEqual(checked, 5)


if __name__ == "__main__":
    torch.set_num_threads(3)
    cv.setNumThreads(1)
    unittest.main(verbosity=2)
