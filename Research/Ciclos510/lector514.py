"""Lectura independiente de una película sin consultar el banco de prueba."""

import argparse, json
from hashlib import sha256
from pathlib import Path
from rutas514 import HERE
import lector502, lector508

SEAL = HERE / "Sello514.json"


def manifest():
    names = """Plan514.md Decision514.md rutas514.py banco514.py puente514.py lotes514.sh
    instante510.py confirmar511.py visibilidad512.py datos512.py train512.py inferir512.py preparar514.py series514.py
    revision513.py politica514.py desarrollo514.py Desarrollo514.json lector514.py
    metricas514.py evaluar514.py paridad514.py pruebas512.py
    nube/matrices.json nube/Nube.json nube/entrenar512.py
    ../Ciclos504/Sello508.json""".split()
    names.extend(
        f"nube/pesos/color{i}.{suffix}" for i in range(16) for suffix in ("json", "npz")
    )
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify(archive=False):
    lector508.verify(archive)
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 514 inválido")


def interpret(signals, x):
    r = lector502.interpret(signals, x)
    if x is None:
        return dict(r, **{"514": None, "reason514": r["reason502"]})
    from inferir512 import predict
    from politica514 import decide

    from visibilidad512 import assess

    r["visible"] = assess(x)
    r["seq"] = predict(x[None])[0]
    return decide(r)


def analyze(path):
    from video496 import extract

    verify()
    r = interpret(*extract(path))
    return {
        k: r[k]
        for k in ("496", "514", "reason514", "tracked", "first", "review", "seq")
        if k in r
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Capilar 514 · investigación retrospectiva")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sellar", action="store_true")
    g.add_argument("--video", type=Path)
    a = p.parse_args()
    if a.sellar:
        from pruebas512 import audit

        lector508.verify()
        audit()
        data = manifest()
        with SEAL.open("x") as f:
            f.write(json.dumps(data, indent=2) + "\n")
    else:
        if not a.video.is_file():
            p.error("Archivo ausente")
        print(json.dumps(analyze(a.video), ensure_ascii=False, allow_nan=False))
