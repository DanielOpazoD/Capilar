"""Leer una toma sin identificadores. Sello de la política y de los recursos entrenados."""

from hashlib import sha256
import json
import argparse
from pathlib import Path
from rutas496 import HERE

SEAL = HERE / "Sello496.json"


def manifest():
    names = """Plan492.md Decision496.md rutas496.py puente496.py lotes496.sh banco496.py
    ventanas492.py datos494.py train494.py inferir493.py incertidumbre495.py Calibracion495.json
    evidencia495.py persistencia496.py politica496.py metricas496.py video496.py
    lector496.py evaluar496.py nube/matrices.json nube/Nube.json nube/entrenar494.py
    ../Ciclos486/Sello490.json ../Ciclos486/SelloControl490.sha256
    ../Ciclos486/correccion486.py ../Ciclos486/especificidad490.py
    ../Ciclos486/politica490.py ../Ciclos486/metricas490.py ../Ciclos486/rutas490.py
    ../Ciclos480/recentrar481.py ../Ciclos480/fijo484.py ../Ciclos480/revision484.py
    ../Ciclos480/politica484.py ../Ciclos480/metricas484.py
    ../Ciclos474/metricas478.py ../Ciclos468/metricas472.py ../Ciclos456/metricas460.py
    ../Ciclos444/metricas448.py""".split()
    names.extend(f"nube/pesos/color{i}.{k}" for i in range(16) for k in ("json", "npz"))
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify(archive=False):
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 496 inválido")
    if not archive:
        from lector490 import verify as previous

        previous()


def interpret(signals, x):
    from politica496 import decide

    if x is None:
        return {"496": None, "reason": signals.get("reject", "sin señal")}
    from evidencia495 import prior, INPUT
    import inferir493, incertidumbre495

    r = prior({k: signals[k] for k in INPUT})
    r["dual"] = inferir493.predict(x[None])[0]
    r["risk"] = incertidumbre495.predict(r)
    return decide(r)


def analyze(path):
    from video496 import extract

    verify()
    r = interpret(*extract(path))
    return {
        k: r[k]
        for k in (
            "496",
            "reason",
            "496T",
            "478R",
            "489T",
            "490",
            "windows",
            "tissue",
            "risk",
            "dual",
        )
        if k in r
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Capilar 496 · medición retrospectiva experimental"
    )
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sellar", action="store_true")
    g.add_argument("--video", type=Path)
    args = p.parse_args()
    if args.sellar:
        from lector490 import verify as previous
        from evidencia495 import hashes

        previous()
        assert (
            hashes() == json.loads((HERE / "Calibracion495.json").read_text())["hashes"]
        )
        data = manifest()
        with SEAL.open("x") as f:
            f.write(json.dumps(data, indent=2) + "\n")
    else:
        if not args.video.is_file():
            p.error("No se encontró el archivo")
        print(json.dumps(analyze(args.video), ensure_ascii=False, allow_nan=False))
