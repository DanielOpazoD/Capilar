"""Comprobar el punto de entrada real en procesos nuevos, sin variables del banco."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "ModeloActual/actual.py"
CAMERA = ROOT / "Ciclos590/ejemplos/par-identico.json"
DUAL = ROOT / "Ciclos584/ejemplos/llega.npz"


def call(*args):
    env = {
        k: v
        for k, v in os.environ.items()
        if k != "PYTHONPATH" and not k.startswith("CAPILAR_")
    }
    return subprocess.run(
        [sys.executable, "-B", str(ENTRY), *map(str, args)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


class Selector(unittest.TestCase):
    def test_predeterminados(self):
        c = json.loads(call().stdout)
        self.assertEqual(c["modelo"], "588B")
        self.assertEqual(c["directa570"]["modelo"], "674")
        for m in (c, c["directa570"]):
            self.assertTrue((ROOT / m["lector"]).is_file())
            self.assertTrue((ENTRY.parent / m["comparacion"]).is_file())

    def test_dos_luces(self):
        p = call(DUAL)
        self.assertEqual(p.returncode, 0, p.stderr)
        val = json.loads(p.stdout)
        self.assertEqual(val["version"], "588B")
        self.assertAlmostEqual(val["candidatoT90"], 6.76218, delta=0.001)

    def test_directa(self):
        p = call(CAMERA, "--retirada-us", 4_000_000)
        self.assertEqual(p.returncode, 0, p.stderr)
        val = json.loads(p.stdout)
        self.assertEqual(val["lector"], "674")
        self.assertIsNone(val["evaluacionTemporal"])
        self.assertTrue(val["cercaDe8"])
        self.assertAlmostEqual(val["T90_663C_s"], 7.54309, delta=0.001)
        self.assertAlmostEqual(val["T90_s"], 7.56036, delta=0.001)
        self.assertAlmostEqual(val["correccion_s"], val["T90_s"] - val["T90_663C_s"])
        self.assertFalse(val["relojes"]["nuevaMedicion"])

    def test_621_archivado(self):
        import lector618

        doc = json.loads(CAMERA.read_bytes())
        t = lector618.analyze(doc, 4_000_000, "621")["T90_s"]
        self.assertAlmostEqual(t, 7.55678, delta=0.001)

    def test_612r_archivado(self):
        import lector612

        doc = json.loads(CAMERA.read_bytes())
        t = lector612.analyze(doc, 4_000_000, "612R")["T90_s"]
        self.assertAlmostEqual(t, 7.55688, delta=0.001)

    def test_607_archivado(self):
        import lector607

        doc = json.loads(CAMERA.read_bytes())
        t = lector607.analyze(doc, 4_000_000, "607")["T90_s"]
        self.assertAlmostEqual(t, 7.59857, delta=0.001)

    def test_formatos(self):
        for args in ((CAMERA,), (DUAL, "--retirada-us", 4000000), (ENTRY,)):
            p = call(*args)
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(p.stdout)


if __name__ == "__main__":
    unittest.main()
