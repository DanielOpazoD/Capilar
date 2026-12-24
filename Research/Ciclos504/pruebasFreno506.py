"""El freno es una función de las señales de una sola película."""

import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import TestCase, main

import freno506 as f


def row():
    return {
        "496": None,
        "tracked": True,
        "valid": 1,
        "risk": {"event": 0.8},
        "neural": dict(
            point=8.10,
            beforeSD=0.20,
            pointSD=0.10,
            event=0.86,
            errorEvent=0.75,
            late=0.55,
        ),
        "residual": dict(side=1, event=0.81, late=0.62, estimate=8.25, rate=0.28),
    }


class Freno506(TestCase):
    def test_conserva(self):
        for side in [-1, 1]:
            r = {"496": dict(t=7.2 if side < 0 else None, side=side)}
            d = f.predict(r)
            self.assertFalse(d["veto"])
            self.assertEqual(d["score"], 0)
            self.assertEqual(r["496"]["side"], side)

    def test_una_sola_pelicula(self):
        r = row()
        original = json.dumps(r)
        p = f.predict(r)
        self.assertEqual(original, json.dumps(r))
        self.assertFalse(p["veto"])
        self.assertAlmostEqual(p["score"], 0.585)
        for t in [None, 1, 7.9, 8, 9.5]:
            self.assertEqual(
                f.predict(
                    dict(
                        r,
                        T=t,
                        key="inventado",
                        seed=77,
                        case="detenida",
                        origin=8,
                        crf=0,
                        limit=0.895,
                    )
                ),
                p,
            )

    def test_sin_senal(self):
        for r in [
            None,
            {},
            dict(row(), tracked=False),
            dict(row(), valid=False),
            dict(row(), risk=None),
            dict(row(), neural={}),
            dict(row(), residual=None),
        ]:
            self.assertTrue(f.predict(r)["veto"])
        for field in ["point", "late", "pointSD", "beforeSD", "event", "errorEvent"]:
            for v in [float("nan"), float("inf"), True, None, "0.40"]:
                r = row()
                r["neural"][field] = v
                self.assertTrue(f.predict(r)["veto"])

    def test_llegada_duracion_y_dispersion(self):
        for group, field, v in [
            ("risk", "event", 0.7999),
            ("neural", "point", 7.999),
            ("neural", "errorEvent", 0.749),
            ("neural", "pointSD", 0.201),
            ("neural", "beforeSD", 0.201),
            ("residual", "event", 0.799),
            ("residual", "side", -1),
            ("residual", "rate", 0),
            ("residual", "estimate", None),
        ]:
            r = row()
            r[group][field] = v
            self.assertTrue(f.predict(r)["veto"])

    def test_frontera(self):
        r = row()
        r["residual"].update(side=None, late=0.42, reason="frontera ambigua")
        self.assertTrue(f.predict(r)["veto"])
        r.update(local={"observed8": 0.10}, stability={"crossing": 8.10})
        self.assertFalse(f.predict(r)["veto"])
        r["local"]["observed8"] = 0.094
        self.assertTrue(f.predict(r)["veto"])

    def test_conflicto(self):
        for exp_time, local, veto in [
            (7.71, 8.39, True),
            (7.35, 8.09, True),
            (7.90, 8.23, False),
            (8.01, 8.80, False),
            (7.90, 8.35, False),
        ]:
            r = row()
            r["residual"].update(rate=math.log(10) / exp_time, estimate=local)
            self.assertEqual(f.predict(r)["veto"], veto)

    def test_portatil(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "entrada.json"
            file.write_text(json.dumps(row()))
            result = subprocess.check_output(
                [sys.executable, "-IB", f.__file__, str(file)], cwd=folder, text=True
            )
            self.assertEqual(json.loads(result), f.predict(row()))

    def test_historico(self):
        here = Path(f.__file__).resolve().parent
        data = json.loads((here / "Desarrollo506.json").read_text())
        self.assertEqual(data["proposals"]["before"], 4)
        self.assertEqual(data["accepted"]["target"], 12)
        self.assertEqual(data["removed"]["target"], 0)
        self.assertEqual(data["accepted"]["before"] + data["accepted"]["control"], 0)
        self.assertEqual(data["accepted"]["hands"], 10)
        if (here.parents[1] / "build/ciclos498/historico.json").exists() and (
            here.parent / "Ciclos498/Evaluacion502.jsonl"
        ).exists():
            from desarrollo506 import run

            self.assertEqual(data, run())


if __name__ == "__main__":
    main()
