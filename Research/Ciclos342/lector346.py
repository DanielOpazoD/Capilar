"""Lector experimental para una sola película. Uso exclusivo de investigación."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from conjunto344 import prepare
from optica342 import capture
from politica346 import decide, predict
from tejido343 import HERE, observation

SEAL = HERE / "Sello346.json"


def signature():
    names = (
        "banco344.py",
        "serie342.py",
        "optica342.py",
        "tejido343.py",
        "conjunto344.py",
        "red345.py",
        "entrenar345.py",
        "politica346.py",
        "lector346.py",
        "Luz342.json",
        "Politica346.json",
        "Entrenamiento345.json",
        "Plan.md",
        "Decision.md",
        "../Ciclos336/Sello339.json",
        "../Ciclos336/simulador338.py",
        "../Ciclos336/camara337.py",
        "../Autonomia80/atlas80.py",
    )
    files = [HERE / k for k in names] + sorted((HERE / "pesos").glob("*.npz"))
    if len(files) != len(names) + 8:
        raise ValueError("Faltan réplicas de la red")
    return {str(f.relative_to(HERE)): sha256(f.read_bytes()).hexdigest() for f in files}


def verify():
    from base339 import verify as previous

    if not __debug__:
        raise ValueError("Habilitar aserciones")
    previous()
    if json.loads(SEAL.read_text()) != signature():
        raise ValueError("Cambió el candidato congelado")


def policy():
    return json.loads((HERE / "Politica346.json").read_text())


def coef():
    return np.array(json.loads((HERE / "Luz342.json").read_text()))


def analyze(path):
    from lector334r import analyze as baseline

    prior = baseline(path)
    a = capture(path)
    if "reject" in a:
        return {"estricto": None, "reason": a["reject"]}
    z = prepare(observation(**a), coef())
    z["valid"] = True
    out = predict({"x": z["x"][None]})
    p = {k: float(out[k][0]) for k in ("score", "t")}
    return decide(prior["334"], prior["side"], z, p, policy()["corrected"])


def display(r):
    a = r["estricto"]
    if not a:
        return "Sin lectura confirmada"
    if a["side"] == 1:
        return "T90 estimado ≥8 s"
    return "T90 estimado " + (
        "<8 s" if a["t"] >= 7.995 else f"{a['t']:.2f} s".replace(".", ",")
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--video", type=Path)
    g.add_argument("--sellar", action="store_true")
    args = ap.parse_args()
    if args.sellar:
        with SEAL.open("x") as f:
            f.write(json.dumps(signature(), indent=2) + "\n")
    verify()
    if args.video:
        if not args.video.is_file():
            ap.error("Archivo no disponible")
        try:
            print("Investigación · 346 estricto ·", display(analyze(args.video)))
        except ValueError as error:
            ap.exit(2, f"Sin lectura · {error}\n")
