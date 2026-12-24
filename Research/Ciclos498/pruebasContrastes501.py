"""Verificar el diseño y reproducir los contrastes sin usar la colección nueva."""

import json
from itertools import product
from unittest import TestCase, main, skipUnless
import numpy as np
import contrastes501 as f


class Unitarios501(TestCase):
    def test_persistencia(self):
        aligned = [2, 2, 0, 0, 0]
        same = [aligned] * 65
        self.assertEqual(f.metrics(same, 240)["persistent"], 1)
        self.assertEqual(f.metrics(same, 300)["persistent"], 1)
        same[4] = [2, 0, 2, 0, 0]
        self.assertEqual(f.metrics(same, 240)["persistent"], 0)
        self.assertEqual(f.metrics(same, 244)["persistent"], 0)
        self.assertEqual(f.metrics(same, 245)["persistent"], 1)
        self.assertEqual(f.view(dict(t90=285), "+30"), {})
        with self.assertRaises(AssertionError):
            f.metrics(same, 301)

    def test_orientacion(self):
        x = np.zeros((5, 9), "int16")
        x[2, 4] = 1
        x[3, 4] = -1
        self.assertEqual(f.agreement(x, x), [2, 2, 0, 0, 0])
        self.assertEqual(f.agreement(x, -x), [2, 0, 2, 0, 0])
        self.assertEqual(f.agreement(x, np.roll(x, 3, axis=1)), [2, 0, 0, 2, 2])
        self.assertEqual(f.agreement(x * 0, x), [0, 0, 0, 0, 2])
        y = np.ones_like(x)
        self.assertEqual(f.metrics([f.agreement(y, y)] * 5, 240)["persistent"], 0)

    def test_ventanas(self):
        def pair(a, b):
            return dict(
                arm=0,
                motion=1,
                sameFile=False,
                views={
                    str(j): dict(persistent=int(j == 285 and a or j == 297 and b))
                    for j in (255, 270, 285, 297)
                },
            )

        sample = f.late_windows(
            [pair(1, 0), pair(1, 0), pair(1, 1), pair(0, 1), pair(0, 0)]
        )
        self.assertEqual(
            (
                sample["ever"],
                sample["lost"],
                sample["gained"],
                sample["byMotion"]["0.1"],
            ),
            (4, 2, 1, 2),
        )

    def test_separar_factores(self):
        rows = []
        for seed, a, b, c, d in product((1, 2), (0, 2), (0, 1), (0, 1), f.CRFS):
            v = dict(persistent=b, local=a * c)
            rows.append(
                dict(
                    seed=seed,
                    arm=a,
                    neighbor=b,
                    motion=c,
                    crf=d,
                    views={"240": v},
                    first=240 if d == 18 else None,
                    t90=240,
                    tissue=230,
                    limit=0.89,
                    glove=True,
                    original=a == b == c == 0,
                )
            )
        data = f.contrasts(*f.groups(rows), "+0")
        self.assertEqual(data["cameraShift0"]["delta"], [0, 0, 2])
        self.assertEqual(data["neighbor18"]["delta"], [1, 0, 0])
        self.assertEqual(data["codec28vs18"]["delta"], [0, -1, 0])
        self.assertEqual(data["camera18"]["delta"], [0, 0, 1])
        self.assertEqual(data["shift28"]["delta"], [0, 0, 1])
        for bad in (
            rows[:-1],
            rows + [rows[0]],
            [dict(rows[0], first=210)] + rows[1:],
            [dict(rows[0], t90=241)] + rows[1:],
        ):
            with self.assertRaises(AssertionError):
                f.groups(bad)

    @skipUnless(f.OLD.exists(), "Requiere los datos de la prueba histórica")
    def test_historico(self):
        self.assertEqual(len(f.hands()), 16)
        old = f.claims()
        self.assertEqual(len(old), 21)
        self.assertEqual(sum(240 <= v["target"] <= 255 for v in old.values()), 17)
        self.assertEqual(
            set(old), {(s, c) for s, codes in f.hands().items() for c in codes}
        )
        self.assertTrue(
            all(r["frame"] < r["target"] <= r["decision"] <= 300 for r in old.values())
        )


RESULT = f.HERE / "Contrastes501.json"


@skipUnless(RESULT.exists(), "Generar los contrastes con simular501.sh --measure")
class Factorial501(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(RESULT.read_text())
        cls.rows = cls.data["pairs"]

    def test_diseno(self):
        idx, seeds = f.groups(self.rows)
        self.assertEqual(len(idx), 384)
        self.assertEqual(len(seeds), 16)
        self.assertEqual(sum(r["original"] for r in self.rows), 48)
        self.assertEqual(sum(240 <= r["t90"] <= 255 for r in self.rows), 336)
        self.assertEqual(sum("claim" in r for r in self.rows), 21)
        self.assertEqual({r["limit"] for r in self.rows}, {0.89, 0.895})
        for r in self.rows:
            self.assertEqual(r["sameFile"], r["key"] == r["control"])
            self.assertTrue(not r["sameFile"] or r["first"] is None)
            self.assertLessEqual(r["tissue"], r["t90"])
            if r["first"] is not None:
                self.assertLessEqual(r["first"], 300)
            for k, v in r["views"].items():
                if v["persistent"]:
                    self.assertGreater(v["local"], 0)
                    self.assertLessEqual(r["first"], int(k) - 4)

    def test_recalcular(self):
        self.assertEqual(self.data["summary"], f.summary(self.rows))
        self.assertEqual(self.data["matchedWindows"], 120)
        self.assertEqual(self.data["summary"]["timingBand"]["n"], 17)
        self.assertEqual(
            self.data["summary"]["timingAll"]["claimed"]["identicalFrames"], 20
        )

    @skipUnless(
        all(
            (f.OLD.parent / p).exists()
            for p in (
                "Evaluacion496.jsonl",
                "HuellaBanco496.json",
                "Colisiones496.json",
            )
        ),
        "Requiere resultados históricos completos",
    )
    def test_replicacion_historica(self):
        self.assertEqual(f.sha256(f.OLD.read_bytes()).hexdigest(), self.data["proof"])
        self.assertEqual(
            {(r["seed"], r["crf"]): r["claim"] for r in self.rows if "claim" in r},
            f.claims(),
        )
        self.assertEqual(f.verify_original(self.rows), 120)
        past = {r["sha"] for r in map(json.loads, f.OLD.read_text().splitlines())}
        for r in self.rows:
            if r["original"]:
                self.assertIn(r["key"], past)
                self.assertIn(r["control"], past)


if __name__ == "__main__":
    main()
