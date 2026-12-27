"""Lectura local de una captura sintética sin consultar bancos de evaluación."""

import csv
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import torch

import lector659 as reader
import perfil656

RELEASE = 4_000_000


def camera():
    """Exportación sintética con 30 cuadros/s y retirada conocida a 4 s."""
    rng = np.random.default_rng(659)
    frames, samples = [], []
    for i in range(421):
        us = round(i * 1_000_000 / 30)
        v = rng.normal(0, 0.004, size=(21, 3))
        if us >= RELEASE:
            deficit = 10 ** (-(((us - RELEASE) / 3_000_000) ** 1.35))
            v[:13] += deficit * np.array([-0.84, -0.39, 1.2])
        zones = [{"status": "direct", "camera": x.tolist()} for x in v]
        if 2_000_000 <= us < RELEASE:
            zones[:13] = [{"status": "lost"} for _ in range(13)]
        frames.append(
            {
                "cameraUS": us,
                "gap": False,
                "issues": [],
                "ring": zones[13:],
                "zones": zones[:13],
            }
        )
        samples.append(
            {
                "settings": [0] * 6,
                "torch": 0,
                "texture": rng.normal(0, 0.02, 21).tolist(),
            }
        )
    refs = [{"count": 30, "state": "ready"} for _ in range(21)]
    return {
        "schema": "capilar-direct-564",
        "path": "camera",
        "windowUS": 1_000_000,
        "gaps": 0,
        "references": refs[:13],
        "ringReferences": refs[13:],
        "frames": frames,
        "auxiliary570": {"samples": samples},
    }


def fake654(z, q, pos):
    """Un campo con valores conocidos para detectar inversiones de tiempo, zona o canal."""
    values = {"ok": np.array([True]), "dt": np.array([0.02]), "t": np.array([3.1])}
    fixed = z[:, 20:, :13, :] * 0.80
    raw = z[:, 20:, :13, 0].mean(2)
    parts = np.stack((0.80 * raw, 0.17 * raw, 0.03 * raw), axis=2)
    return values, parts, fixed


def cli(*args):
    output = io.StringIO()
    with (
        patch.object(sys, "argv", ["lector659.py", *map(str, args)]),
        redirect_stdout(output),
    ):
        reader.main()
    return json.loads(output.getvalue())


class Entry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.doc = camera()
        cls.z, cls.q, cls.pos, why = reader.lector627.signals(cls.doc, RELEASE)
        if why:
            raise AssertionError(why)

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.input = self.path / "simulada.json"
        self.input.write_text(json.dumps(self.doc, allow_nan=False))
        self.fixed = self.path / "fija.csv"

    def check_csv(self, expected):
        with self.fixed.open() as file:
            header, *rows = csv.reader(file)
        self.assertEqual(tuple(header), reader.HEADER)
        self.assertEqual(len(rows), 101 * 13)
        grid = np.array(rows, float).reshape(101, 13, 7)
        np.testing.assert_allclose(
            grid[:, :, 0], np.repeat(np.arange(101)[:, None] / 10, 13, 1)
        )
        np.testing.assert_array_equal(grid[:, :, 1], np.tile(np.arange(13), (101, 1)))
        np.testing.assert_allclose(grid[:, :, 2:4], np.tile(reader.C, (101, 1, 1)))
        np.testing.assert_allclose(grid[:, :, 4:], expected, atol=1e-6)

    def test_archived(self):
        for name in reader.lector652.MODES:
            ref = reader.lector652.analyze(self.doc, RELEASE, name)
            self.assertEqual(reader.analyze(self.doc, RELEASE, name), ref)
            self.assertIsNotNone(ref["T90_s"])
        with patch.object(
            reader.inferir654, "predict", side_effect=fake654
        ) as regional:
            extra = reader.analyze(self.doc, RELEASE, "648S", fixed_file=self.fixed)
        regional.assert_called_once()
        self.check_csv(0.8 * self.z[20:, :13])
        self.assertEqual(extra["muestrasLuzConstante"], 1313)
        ref = reader.lector652.analyze(self.doc, RELEASE, "648S")
        self.assertEqual({k: extra[k] for k in ref}, ref)

    def test_new_route_one_inference(self):
        color = self.path / "zonas.csv"
        components = self.path / "componentes.csv"
        rule = Mock(
            return_value={"648S": np.array([np.nan]), "ensayo": np.array([3.0])}
        )
        projection = Mock(side_effect=perfil656.extract)
        modules = {
            "decision657": SimpleNamespace(candidates=rule),
            "perfil656": SimpleNamespace(extract=projection),
        }
        with (
            patch.dict(sys.modules, modules),
            patch.object(reader, "MODES", ("ensayo", "648S")),
            patch.object(reader.inferir654, "predict", side_effect=fake654) as regional,
        ):
            result = cli(
                self.input,
                "--modo",
                "ensayo",
                "--retirada-us",
                RELEASE,
                "--referencia-s",
                3.2,
                "--guardar-color",
                color,
                "--guardar-componentes",
                components,
                "--guardar-luz-constante",
                self.fixed,
            )
        regional.assert_called_once()
        projection.assert_called_once()
        rule.assert_called_once()
        self.assertEqual(len(rule.call_args.args), 8)
        self.assertEqual(rule.call_args.args[-1].shape, (1, len(perfil656.FIELDS)))
        self.assertEqual(result["T90_s"], 3.0)
        self.assertTrue(result["relojes"]["nuevaMedicion"])
        self.assertAlmostEqual(result["evaluacionTemporal"]["error_s"], 0.2)
        self.assertIn("654", result["origenComponentes"])
        self.assertEqual(len(color.read_text().splitlines()), 1314)
        self.check_csv(0.8 * self.z[20:, :13])
        with components.open() as file:
            _, *rows = csv.reader(file)
        t, raw, tissue, light, sensor, residue = np.array(rows, float).T
        np.testing.assert_allclose(t, np.arange(101) / 10)
        np.testing.assert_allclose(raw - tissue - light - sensor, residue, atol=1e-6)

    def test_invalid_and_no_export(self):
        with self.assertRaises(ValueError):
            reader.predict(self.z, self.q, self.pos, "desconocido")
        with self.assertRaises(TypeError):
            reader.analyze([], RELEASE, "648S")
        z = self.z.copy()
        z[25, 0, 0] = np.nan
        self.assertIsNone(reader.predict(z, self.q, self.pos, "648S")[0])
        with patch.object(reader.inferir654, "predict") as regional:
            result = reader.analyze(
                self.doc, RELEASE + 1, "648S", fixed_file=self.fixed
            )
            regional.assert_not_called()
        self.assertIsNone(result["T90_s"])
        self.assertNotIn("muestrasLuzConstante", result)
        self.assertFalse(self.fixed.exists())
        with self.assertRaises(ValueError):
            reader.write_fixed(self.fixed, np.full((101, 13, 3), np.inf))
        self.assertFalse(self.fixed.exists())

    def test_rejection_and_late_time(self):
        rule = Mock(
            return_value={"648S": np.array([2.93]), "ensayo": np.array([np.nan])}
        )
        with (
            patch.dict(sys.modules, {"decision657": SimpleNamespace(candidates=rule)}),
            patch.object(reader, "MODES", ("ensayo", "648S")),
            patch.object(reader.inferir654, "predict", side_effect=fake654),
        ):
            result = reader.analyze(self.doc, RELEASE, "ensayo", fixed_file=self.fixed)
            self.assertTrue(result["relojes"]["medicionRetirada"])
            self.assertIsNone(result["T90_s"])
            self.assertIn("motivo", result)
            self.check_csv(0.8 * self.z[20:, :13])
            rule.return_value["ensayo"][0] = 8.01
            with self.assertRaises(ValueError):
                reader.analyze(self.doc, RELEASE, "ensayo")

    def test_export_guards(self):
        other = self.path / "otra.csv"
        with self.assertRaises(ValueError):
            reader.analyze(self.doc, RELEASE, "648S", self.fixed, other, self.fixed)
        with self.assertRaises(ValueError):
            reader.analyze(self.doc, RELEASE, "648S", other, self.fixed, self.fixed)
        self.fixed.write_text("preservar")
        with self.assertRaises(FileExistsError):
            reader.analyze(self.doc, RELEASE, "648S", other, fixed_file=self.fixed)
        self.assertEqual(self.fixed.read_text(), "preservar")
        self.assertFalse(other.exists())
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli(
                self.input,
                "--modo",
                "648S",
                "--retirada-us",
                RELEASE,
                "--guardar-luz-constante",
                other,
                "--referencia-s",
                9,
            )
        self.assertFalse(other.exists())

    @unittest.skipUnless(reader.CURRENT, "Aún no se ha publicado Adopcion659.json")
    def test_adopted_cli(self):
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                reader.__file__,
                str(self.input),
                "--retirada-us",
                str(RELEASE),
                "--guardar-luz-constante",
                str(self.fixed),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["lector"], reader.CURRENT)
        ref = reader.predict(self.z, self.q, self.pos)[0]
        if ref is None:
            self.assertIsNone(result["T90_s"])
        else:
            self.assertAlmostEqual(result["T90_s"], ref, delta=1e-4)
            self.assertTrue(0 < ref <= 8)
        _, _, expected = reader.inferir654.predict(
            self.z[None], self.q[None], self.pos[None]
        )
        self.check_csv(expected[0])


if __name__ == "__main__":
    unittest.main()
