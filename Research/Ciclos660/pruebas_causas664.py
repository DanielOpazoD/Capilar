"""Auditoría de controles con familias ficticias y cambios compensados."""

import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from pruebas_evaluar630 import example

import precision665
from confirmar665 import replicate
from evaluar664 import BASE, evaluate, rank, save
from pruebas_evaluar664 import fixture
from visor664 import prepare


def series():
    data = example(12)
    for _, m in data.values():
        m[BASE] = m.pop("629")
        m[BASE][::8] = m["nuevo"][::8] = 7.5
    return data


class Causes(unittest.TestCase):
    def test_swap_mixed_alarms(self):
        groups = series()
        # Dos cámaras cambian una misma falsa alarma de una familia a otra.
        for cam in ("base", "deriva"):
            m = groups[cam][1]
            m[BASE][5], m["nuevo"][21] = 7.49, 7.66
            m["nuevo"][23] = 7.9
        # La tercera cámara fechó ambas escenas, con exactamente medio segundo de diferencia.
        groups["tono"][1]["nuevo"][21] = 8.0
        report = evaluate({"demo": groups}, 20)
        audit = report["causas"]["total"]["general"]
        a = audit["base"]["nuevo"]["mixta"]
        self.assertEqual(
            (a["previas"], a["actuales"], a["evitadas"], a["nuevas"]), (1, 1, 1, 1)
        )
        self.assertEqual(audit["tono"]["nuevo"]["mixta"]["ambasCercanas"], 0)
        joint = audit["juntas"]["nuevo"]["mixta"]
        self.assertEqual((joint["tomas"], joint["familias"]), (18, 6))
        self.assertEqual(
            (joint["nuevas"], joint["evitadas"], joint["ambasCercanas"]), (3, 2, 2)
        )
        self.assertEqual(
            (joint["gananSeparacion"], joint["pierdenSeparacion"], joint["separadas"]),
            (2, 3, 15),
        )
        self.assertEqual(
            (
                joint["familiasConAlarma"],
                joint["familiasConAlarmaNueva"],
                joint["familiasSinAlarmaAhora"],
            ),
            (1, 1, 1),
        )
        self.assertEqual(
            (joint["familiasAciertoSinAlarma"], joint["familiasSeparadasEnTodas"]),
            (5, 5),
        )
        self.assertEqual(audit["juntas"]["nuevo"]["pendiente"]["nuevas"], 2)
        self.assertFalse(report["decision"]["elegibles"]["nuevo"])
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            save({"demo": groups}, report, p)
            with (p / "Causas664.csv").open() as f:
                z = [
                    r
                    for r in csv.DictReader(f)
                    if r["replica"] == "total"
                    and r["origen"] == "general"
                    and r["lector"] == "nuevo"
                    and r["camara"] == "juntas"
                ]
            self.assertEqual(sum(int(r["nuevas"]) for r in z if r["tipo"] == "fp"), 3)
            self.assertEqual(
                sum(int(r["nuevas"]) for r in z if r["tipo"] == "anticipacion"), 2
            )
        audit["tono"]["nuevo"]["mixta"]["actuales"] += 1
        with self.assertRaises(ValueError):
            prepare(report)

    def test_shuffle_and_two_alerts_in_one_family(self):
        data = series()
        for _, m in data.values():
            m[BASE][5] = 7.18
            m["nuevo"][5] = 7.19
            m["nuevo"][16] = np.nan
            m["nuevo"][1] = 7.5
        expected = evaluate({"f": data}, 20)["causas"]["total"]["general"]["juntas"]
        rng = np.random.default_rng(661)
        idx = rng.permutation(len(data["tono"][0]))
        other = {
            k: ([rows[j] for j in idx], {name: v[idx] for name, v in preds.items()})
            for k, (rows, preds) in data.items()
        }
        actual = evaluate({"f": other}, 20)["causas"]["total"]["general"]["juntas"]
        self.assertEqual(expected, actual)
        self.assertEqual(actual["nuevo"]["mixta"]["familiasSeparadasEnTodas"], 4)
        self.assertEqual(actual["nuevo"]["mixta"]["familiasConAlarmaNueva"], 0)
        self.assertEqual(actual["nuevo"]["sombra"]["familiasConAlarmaNueva"], 1)
        self.assertEqual(actual["nuevo"]["mixta"]["pierdenSeparacion"], 3)

    def test_duplicated_cause(self):
        data = series()
        for rows, _ in data.values():
            rows[3]["caso"] = "mixta"
        with self.assertRaisesRegex(ValueError, "causa"):
            evaluate({"f": data}, 20)

    def test_compatibility_when_no_winner(self):
        data = series()
        first = evaluate({"f": data}, 20)["decision"]
        self.assertEqual(rank(first), [])
        for _, scores in data.values():
            scores.pop("nuevo")
        second = evaluate({"g": data}, 20)
        self.assertEqual(replicate(first, second["decision"])["lector"], BASE)
        self.assertEqual(prepare(second)["orden"], [])

    def test_fixed_order(self):
        first = evaluate({"f": fixture()}, 20)["decision"]
        self.assertEqual(rank(first), ["661T", "662S"])
        confirm = fixture(200)
        for _, scores in confirm.values():
            del scores["663A"]
            scores["661T"], scores["662S"] = scores["662S"], scores["661T"]
        second = evaluate({"g": confirm}, 20)["decision"]
        self.assertEqual(rank(second), ["662S", "661T"])
        self.assertEqual(replicate(first, second)["lector"], "661T")
        confirm["tono"][1]["661T"][5] = 7.45
        second = evaluate({"g": confirm}, 20)["decision"]
        self.assertEqual(replicate(first, second)["lector"], "662S")
        with self.assertRaises(ValueError):
            replicate(first, first)

    def test_cpu_audit_finds_alarms(self):
        data = series()
        rows, models = data["base"]
        names = list(models)
        old = np.column_stack(list(models.values()))
        mask = np.ones(len(rows), bool)
        new = old.copy()
        new[0, names.index("nuevo")] = 8
        with (
            TemporaryDirectory() as folder,
            patch.object(precision665, "EXAM", {"t"}),
            patch.object(precision665, "CONFIRM", {}),
            patch.object(precision665, "CAMERAS", ["z"]),
            patch.object(precision665, "rows", lambda _: rows),
        ):
            p = Path(folder)
            (p / "Adopcion665.json").write_text(json.dumps({"actual": "nuevo"}))

            def run():
                np.savez(p / "tz_cpu.npz", names=names, batch=old, cpu=new, mask=mask)
                precision665.run(p)

            run()
            self.assertEqual(
                len(json.loads((p / "Transiciones665.json").read_bytes())), 1
            )
            new[5, names.index("nuevo")] = 6.95
            with self.assertRaisesRegex(ValueError, "alarma"):
                run()
