"""Controles de integridad y compatibilidad del par sintético de 32 cuadros."""
import hashlib
import json
import struct
import sys
import tempfile
from pathlib import Path

import numpy as np
from importar162 import FRAME, compare, run, to_video, validate, require


def reject(work):
    try:
        work()
    except ValueError:
        return
    raise AssertionError("Se aceptó una entrada incompatible")


def fake_reader():
    class Trace:
        def __init__(self):
            self.calls = []

        def analyze(self, path, direct=False):
            self.calls.append((path,direct))
            t = 3.0 if path == "a" else 3.3 if direct else 8.8
            return dict(confirmed=True,reason="control",event=dict(t90=t))
    reader = Trace()
    report = compare(reader,166,"a","b")
    require(reader.calls == [("a",True),("b",False),("b",True)],"Relojes incorrectos")
    require(report["delta_restauracion_mov_s"] is None and
            report["delta_mov_menos_directo_mismo_reloj_s"] == 0.3,"Intervalo mal tratado")


def tests(src):
    meta = validate(src)
    require(len(meta["directUS"]) == 32 and meta["gaps"] == 1, "La prueba requiere reloj irregular")
    source = src.read_bytes()
    require(struct.unpack("<3H",source[8:14]) == (170*225+85,120*225,40*225),"RGB inexacto")
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        altered = root/"alterado.cap162"
        output = root/"pareja"
        altered.write_bytes(source[:-1])
        reject(lambda: run(altered,output))
        require(not output.exists(),"Se publicó una extracción incompleta")
        for index in (0,56,8+32*FRAME,8+64*FRAME,len(source)-1):
            data = bytearray(source)
            data[index] ^= 1
            altered.write_bytes(data)
            reject(lambda: validate(altered))
        n, = struct.unpack("<I",source[-36:-32])
        base = source[:-36-n]

        def amend(payload, manifest):
            fields = json.dumps(manifest).encode()
            block = payload + fields + struct.pack("<I",len(fields))
            altered.write_bytes(block+hashlib.sha256(block).digest())

        for key, value in (("width",145),("height",1920),("gaps",0),("layout","BGR"),
                           ("version",2),("movieBytes",1),("directUS",[0]*32),
                           ("decodedUS",[x+4001 for x in meta["directUS"]])):
            amend(base,{**meta,key:value})
            reject(lambda: validate(altered))
        amend(base[:8]+b"\xff\xff"+base[10:],meta)
        reject(lambda: run(altered,output))
        require(not output.exists(),"Publicación tras error de rango")
        result = run(src,output)
        require(result["cuadros"]==32 and result["saltos"]==1,"Reloj alterado")
        require((output/"Original.mov").read_bytes()==(src.parent/"Toma.mov").read_bytes(),
                "El MOV original no coincide")
        require(output.stat().st_mode & 0o077 == 0 and
                all(p.stat().st_mode & 0o077 == 0 for p in output.iterdir()),"Permisos")
        reject(lambda: run(src,output))
        reject(lambda: run(src,root/"inexistente"/"pareja"))
        frames = np.broadcast_to(np.uint16(4000),(1200,256,144,3))
        pts = [round(i*1e6/30)+i%9 for i in range(1200)]
        to_video(root/"limite.mov",frames,pts)
    fake_reader()
    print("PASS · integridad, forma, reloj irregular, exportación, 1200 PTS y selección de lector")


if __name__=="__main__":
    tests(Path(sys.argv[1]))
