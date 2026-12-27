"""Comparador retrospectivo para un solo video. Sin metadatos del simulador."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
from optica342 import capture
from tejido343 import observation

from banco348 import HERE
from forma349 import view
from politica351 import configuration, decision, integrate
from red350 import ensemble

SEAL = HERE / "Sello352.json"


def signature():
    names = [
        "Plan.md",
        "Decision.md",
        "banco348.py",
        "capturar348.py",
        "forma349.py",
        "perfiles349.py",
        "red350.py",
        "perfil350.py",
        "lineal350.py",
        "entrenar350.py",
        "ajustar351.py",
        "politica351.py",
        "lector352.py",
        "Entrenamiento350.json",
        "Confianza351.json",
        "entorno.sh",
        "escena.sh",
        "../Ciclos342/Sello346.json",
        "../Ciclos342/Archivo346.csv",
        "../Ciclos342/Examen346.csv",
        "../Ciclos342/Replica346.csv",
    ]
    weights = sorted((HERE / "pesos").glob("*.npz"))
    if len(weights) != 15:
        raise ValueError("Faltan réplicas")
    return {
        str(p.relative_to(HERE)): sha256(p.read_bytes()).hexdigest()
        for p in [*[HERE / name for name in names], *weights]
    }


def verify():
    from lector346 import verify as previous

    if not __debug__:
        raise ValueError("Se requieren aserciones")
    previous()
    if json.loads(SEAL.read_text()) != signature():
        raise ValueError("El candidato cambió")


def analyze(path):
    from lector334r import analyze as base

    prior = base(path)
    p = prior["334"]
    old = (
        {"t": float(p["t90"]), "at": float(p["at"]), "side": int(prior["side"])}
        if p
        else None
    )
    a = capture(path)
    if "reject" in a:
        return (
            {"base": old, "mezcla": old, "amplio": old, "filtro": None},
            0.0,
            a["reject"],
        )
    x = view(observation(**a))
    z = {k: np.array([v], dtype="f") for k, v in x.items()}
    z["valid"] = np.array([True])
    n = integrate(z, ensemble(z, False))[0]
    readings, w, _ = decision(old, n, configuration())
    return readings, w, None


def show(r):
    if not r:
        return "sin lectura"
    if r["side"] == 0:
        return "incierto respecto de 8 s"
    if r["side"] > 0:
        return "≥8 s"
    return "<8 s" if r["t"] >= 7.995 else f"{r['t']:.2f} s".replace(".", ",")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--video", type=Path)
    group.add_argument("--sellar", action="store_true")
    args = ap.parse_args()
    if args.sellar:
        payload = signature()
        with SEAL.open("x") as f:
            f.write(json.dumps(payload, indent=2) + "\n")
    verify()
    if args.video:
        if not args.video.is_file():
            ap.error("Archivo no disponible")
        try:
            readings, weight, reason = analyze(args.video)
        except ValueError as exc:
            ap.exit(2, f"Sin lectura · {exc}\n")
        print("Laboratorio 352 · investigación retrospectiva")
        print("334R ·", show(readings["base"]))
        print("Mezcla ·", show(readings["mezcla"]))
        if reason:
            print("Seguimiento ·", reason)
