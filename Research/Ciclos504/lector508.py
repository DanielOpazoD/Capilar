"""Lectura independiente de una película sin consultar el banco de prueba."""

import argparse, json
from hashlib import sha256
from pathlib import Path
from rutas508 import HERE
import lector502

SEAL = HERE / "Sello508.json"


def manifest():
    names = """Plan508.md Decision508.md rutas508.py banco508.py puente508.py lotes508.sh
    soporte507.py memoria504.py datos505.py train505.py inferir505.py preparar508.py secuencias505.py
    freno506.py politica507.py desarrollo507.py Desarrollo507.json lector508.py
    metricas508.py evaluar508.py paridad508.py pruebas505.py
    nube/matrices.json nube/Nube.json nube/entrenar505.py
    ../Ciclos498/Sello502.json""".split()
    names.extend(
        f"nube/pesos/color{i}.{suffix}" for i in range(16) for suffix in ("json", "npz")
    )
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify(archive=False):
    lector502.verify(archive)
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 508 inválido")


def interpret(signals, x):
    r = lector502.interpret(signals, x)
    if x is None:
        return dict(r, **{"508": None, "reason508": r["reason502"]})
    from inferir505 import predict
    from politica507 import decide

    from soporte507 import support

    r["visible"] = support(x)
    r["seq"] = predict(x[None])[0]
    return decide(r)


def analyze(path):
    from video496 import extract

    verify()
    r = interpret(*extract(path))
    return {
        k: r[k]
        for k in ("496", "508", "reason508", "tracked", "memory", "brake", "seq")
        if k in r
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Capilar 508 · investigación retrospectiva")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sellar", action="store_true")
    g.add_argument("--video", type=Path)
    a = p.parse_args()
    if a.sellar:
        from pruebas505 import audit

        lector502.verify()
        audit()
        data = manifest()
        with SEAL.open("x") as f:
            f.write(json.dumps(data, indent=2) + "\n")
    else:
        if not a.video.is_file():
            p.error("Archivo ausente")
        print(json.dumps(analyze(a.video), ensure_ascii=False, allow_nan=False))
