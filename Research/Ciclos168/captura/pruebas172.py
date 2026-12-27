"""Pruebas de contrato sin ejecutar las redes ni leer material de personas."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from comparar172 import REFERENCE, markdown, paired, reading, summarize
from preparar172 import DIRECT, FILES, FIXTURES, MOV, check, digest, load, paths


def event(t, start=3.5):
    return dict(confirmed=np.bool_(True),reason="confirmado",
                event=dict(t90=np.float64(t),at=9.9,onset=start))


NO = dict(confirmed=False,reason="sin cruce",event=None)


class Trace:
    def __init__(self,*outcomes):
        self.outcomes = iter(outcomes)
        self.calls = []

    def analyze(self,path,direct=False):
        self.calls.append((path.name,direct))
        return next(self.outcomes)


class Adapter(unittest.TestCase):
    def test_routing(self):
        reader = Trace(event(6.1),event(6.3,3.6))
        row = paired(reader,Path("toma"),"completa")
        self.assertEqual(reader.calls,[(DIRECT,True),(MOV,False)])
        self.assertEqual(row["delta_mov_menos_directo_s"],0.2)
        self.assertEqual(row["delta_onset_s"],0.1)
        self.assertEqual(row["delta_at_s"],0.0)

    def test_interval(self):
        for t in [8,9,10,10.1]:
            row = paired(Trace(event(t),event(5)),Path("toma"),"Lento")
            self.assertIsNone(row["directo"]["t90_s"])
            self.assertIsNone(row["delta_mov_menos_directo_s"])
            self.assertEqual(row["directo"]["estado"],"intervalo" if t <= 10 else "fuera")

    def test_half_second(self):
        row = paired(Trace(event(REFERENCE+0.5),event(REFERENCE-0.49)),Path("toma"),"completa")
        self.assertFalse(row["directo"]["error_menor_de_medio_segundo"])
        self.assertTrue(row["decodificado"]["error_menor_de_medio_segundo"])

    def test_abstention(self):
        row = paired(Trace({**NO,"event":event(3)["event"]},event(3)),Path("toma"),"ejemplo")
        self.assertFalse(row["misma_decision"])
        self.assertIsNone(row["directo"]["t90_s"])
        self.assertIsNone(row["delta_mov_menos_directo_s"])

    def test_report_and_controls(self):
        rows = []
        for name in FIXTURES:
            rows.append(paired(Trace(NO,event(3) if name=="brusca" else NO),Path("toma"),name))
        totals = summarize(rows)
        self.assertEqual(totals["decodificado"]["controles_confirmados"],["brusca"])
        self.assertEqual(totals["directo"]["controles_confirmados"],[])
        self.assertEqual(totals["decisiones_concordantes"],4)
        self.assertEqual(totals["cuadros_por_rama"],2894)
        self.assertIn("brusca",markdown(dict(tomas=rows,resumen=totals)))
        json.dumps(rows,allow_nan=False)
        with self.assertRaises(ValueError):
            summarize(rows[:-1])

    def test_broken_reader_is_not_an_abstention(self):
        for outcome in [event(np.nan),event(1,np.inf),dict(NO,confirmed=True)]:
            with self.assertRaises(ValueError):
                reading(Trace(outcome),Path("toma"),True)

    def test_reject_foreign_name(self):
        with self.assertRaises(ValueError):
            paths("otra")

    def test_integrity(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            src = root/"test.cap162"
            src.write_bytes(b"prueba")
            for key in FILES:
                (root/key).write_bytes(key.encode())
            row = dict(sha256_cap162=digest(src),sha256_mov={k:digest(root/k) for k in FILES})
            check(row,src,root)
            (root/DIRECT).write_bytes(b"cambiado")
            with self.assertRaises(ValueError):
                check(row,src,root)


if __name__ == "__main__":
    unittest.main()
