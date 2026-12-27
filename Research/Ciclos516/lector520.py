"""Lectura independiente de una película sin consultar el banco de prueba."""

import argparse, json
from hashlib import sha256
from pathlib import Path
from rutas520 import HERE
import lector514

SEAL = HERE / "Sello520.json"


def manifest():
    names = """Plan520.md Decision520.md rutas520.py banco520.py puente520.py lotes520.sh
    zonas516.py comun518.py train517.py inferir517.py preparar520.py series520.py
    politica520.py desarrollo520.py Desarrollo520.json lector520.py
    metricas520.py evaluar520.py paridad520.py pruebas517.py
    nube/matrices.json nube/Nube.json nube/entrenar517.py
    ../Ciclos510/Sello514.json auditar520.py huella520.py restaurar519.py replica520.py ../Ciclos510/Entradas514R.npz""".split()
    names.extend(
        f"nube/pesos/color{i}.{suffix}" for i in range(16) for suffix in ("json", "npz")
    )
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify(archive=False):
    lector514.verify(archive)
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 520 inválido")


def interpret(signals, x):
    r = lector514.interpret(signals, x)
    if x is None:
        return dict(r, **{"520": None, "reason520": r["reason502"]})
    from inferir517 import predict
    from politica520 import decide

    from zonas516 import predict as zone

    r["zones"] = zone(x)
    r["geo"] = predict(x[None])[0]
    return decide(r)


def analyze(path):
    from video496 import extract

    verify()
    r = interpret(*extract(path))
    return {
        k: r[k]
        for k in (
            "496",
            "520",
            "reason520",
            "tracked",
            "zones",
            "common",
            "geo",
            "514R",
        )
        if k in r
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Capilar 520 · investigación retrospectiva")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sellar", action="store_true")
    g.add_argument("--video", type=Path)
    a = p.parse_args()
    if a.sellar:
        from pruebas517 import audit

        lector514.verify()
        audit()
        data = manifest()
        with SEAL.open("x") as f:
            f.write(json.dumps(data, indent=2) + "\n")
    else:
        if not a.video.is_file():
            p.error("Archivo ausente")
        print(json.dumps(analyze(a.video), ensure_ascii=False, allow_nan=False))
