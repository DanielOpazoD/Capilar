"""Lector de investigación para una película sin usar etiquetas ni videos de referencia."""

import argparse, json
from hashlib import sha256
from pathlib import Path
from rutas526 import HERE
import lector520

SEAL = HERE / "Sello526.json"


def manifest():
    names = """Plan526.md Decision526.md rutas526.py intervenciones522.py auditar523.py controles523.py contraste524.py
    train525.py inferir525.py pruebas525.py politica526.py lector526.py evaluar526.py metricas526.py
    historia526.py predecir526.py desarrollo526.py Desarrollo526.json banco526.py extraer526.py guardar526.py
    nube/entrenar525.py nube/Nube.json nube/matrices.json ../Ciclos516/Sello520.json""".split()
    names.extend(f"nube/pesos/color{i}.{s}" for i in range(16) for s in ("json", "npz"))
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify(archive=False):
    lector520.verify(archive)
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 526 inválido")


def interpret(signals, x, red=None, diagnostics=False):
    from politica526 import decide, OMIT
    from politica520 import classify
    from intervenciones522 import regions
    from inferir525 import predict

    if x is None:
        return dict.fromkeys(["496", "520", "520R", "526", *OMIT]) | {
            "reason526": signals.get("reject", "sin señal"),
            "valid": 0,
            "tracked": 0,
            "patches": [],
        }
    q = lector520.interpret(signals, x)
    q["520R"] = classify(q, legacy=False)[0]
    q["red"] = red if red is not None else predict(x[None])[0]
    q["patches"] = regions(x) if q["tracked"] and not q["496"] else []
    return decide(q, diagnostics)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    opt = ap.add_mutually_exclusive_group(required=True)
    opt.add_argument("--sellar", action="store_true")
    opt.add_argument("--video", type=Path)
    args = ap.parse_args()
    if args.sellar:
        from pruebas525 import audit

        lector520.verify()
        audit()
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    else:
        from video496 import extract

        verify()
        q = interpret(*extract(args.video))
        print(
            json.dumps(
                {k: q[k] for k in ("496", "526", "reason526", "tracked")},
                ensure_ascii=False,
                allow_nan=False,
            )
        )
