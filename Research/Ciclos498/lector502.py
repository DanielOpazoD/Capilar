"""Una toma por llamada. Usa imágenes y tiempos del archivo, nunca su etiqueta."""

from hashlib import sha256
import argparse
import json
from pathlib import Path
from rutas502 import HERE
import lector496

SEAL = HERE / "Sello502.json"


def manifest():
    names = """Plan502.md Decision502.md rutas502.py banco502.py puente502.py lotes502.sh
    residual498.py datos500.py train500.py inferir500.py preparar502.py politica502.py
    metricas502.py evaluar502.py lector502.py paridad502.py Desarrollo500.json
    desarrollo500.py nube/matrices.json nube/Nube.json nube/entrenar500.py
    ../Ciclos492/Sello496.json""".split()
    names.extend(
        f"nube/pesos/color{i}.{suffix}" for i in range(16) for suffix in ("json", "npz")
    )
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify(archive=False):
    lector496.verify(archive)
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 502 inválido")


def interpret(signals, x):
    from politica502 import decide
    from datos500 import feature
    import inferir500

    r = lector496.interpret(signals, x)
    if x is None:
        return dict(r, **{"502": None, "reason502": r["reason"]})
    r["neural"] = inferir500.predict(feature(r, x)[None])[0]
    return decide(r)


def analyze(path):
    from video496 import extract

    verify()
    r = interpret(*extract(path))
    return {
        k: r[k]
        for k in (
            "496",
            "502",
            "reason",
            "reason502",
            "residual",
            "neural",
            "risk",
            "tracked",
        )
        if k in r
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Capilar 502 · investigación retrospectiva")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sellar", action="store_true")
    g.add_argument("--video", type=Path)
    a = p.parse_args()
    if a.sellar:
        from desarrollo500 import audit

        lector496.verify()
        audit()
        data = manifest()
        with SEAL.open("x") as f:
            f.write(json.dumps(data, indent=2) + "\n")
    else:
        if not a.video.is_file():
            p.error("Archivo ausente")
        print(json.dumps(analyze(a.video), ensure_ascii=False, allow_nan=False))
