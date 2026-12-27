"""Comparador de investigación por video. Tiempos internos sin publicar después de 8 s."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from lector352 import show
from lector352 import verify as previous
from optica342 import capture
from tejido343 import observation

from banco354 import HERE
from medir355 import HISTORY, measurements
from politica357 import config, decide
from preparar355 import combine, raw

SEAL = HERE / "Sello358.json"


def signature():
    names = [
        "banco354.py",
        "capturar354.py",
        "auditar354.py",
        "preparar355.py",
        "luz355.py",
        "red355.py",
        "entrenar355.py",
        "medir355.py",
        "selector356.py",
        "respaldo357.py",
        "politica357.py",
        "lector358.py",
        "Plan.md",
        "Decision.md",
        "Luz355.json",
        "Selector356.json",
        "Limites357.json",
        "Entrenamiento355.json",
        "Auditoria354.json",
        "escena.sh",
        "entorno.sh",
    ]
    weights = sorted((HERE / "pesos").glob("*.npz"))
    assert len(weights) == 6
    prev = [
        "Sello352.json",
        "Examen352.csv",
        "Replica352.csv",
        "Desarrollo352.csv",
        "Regresion352.csv",
        "Adicional352.csv",
        "SinRampa352.csv",
    ]
    files = {name: HERE / name for name in names} | {
        str(p.relative_to(HERE)): p for p in weights
    }
    files.update({"../Ciclos348/" + name: HISTORY / name for name in prev})
    return {k: sha256(v.read_bytes()).hexdigest() for k, v in files.items()}


def verify():
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    previous()
    if json.loads(SEAL.read_text()) != signature():
        raise ValueError("Cambió el candidato 358")


def analyze(path):
    from lector334r import analyze as baseline

    r = baseline(path)
    p = r["334"]
    old = (
        {"t": float(p["t90"]), "side": int(r["side"]), "at": float(p["at"])}
        if p
        else None
    )
    a = capture(path)
    if "reject" in a:
        return {
            "base": old,
            "mezcla": old,
            "selector": old,
            "principal": old,
            "filtro": None,
            "amplia": old,
        }, a["reject"]
    info, _ = measurements(combine([raw(observation(**a))]))
    decisions, diagnostic = decide(old, info[0], config())
    return decisions, diagnostic["route"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sellar", action="store_true")
    group.add_argument("--video", type=Path)
    args = parser.parse_args()
    if args.sellar:
        previous()
        with SEAL.open("x") as f:
            f.write(json.dumps(signature(), indent=2) + "\n")
    verify()
    if args.video:
        if not args.video.is_file():
            parser.error("Falta el archivo")
        try:
            out, why = analyze(args.video)
        except ValueError as exc:
            parser.exit(2, f"Sin lectura · {exc}\n")
        print("Laboratorio 358 · retrospectivo y experimental")
        for k, name in [("base", "334R"), ("mezcla", "352"), ("principal", "358")]:
            print(name, "·", show(out[k]))
        if not out["principal"]:
            print("Sin admisión ·", why)
