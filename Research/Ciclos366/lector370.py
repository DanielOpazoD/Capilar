"""Lector experimental sobre una película. Verifica la cadena de dependencias."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from lector364 import display
from lector364 import verify as previous

from banco366 import HERE
from politica369 import MODES, predict

SEAL = HERE / "Sello370.json"


def manifest():
    names = (
        [
            "Plan.md",
            "Decision.md",
            "Entrenamiento367.json",
            "Barajado368.json",
            "../Ciclos360/Sello364.json",
        ]
        + [
            p.name
            for p in HERE.glob("*.py")
            if p.stem[-3:] in ("366", "367", "368", "369")
        ]
        + ["lector370.py", "entorno.sh", "simular.sh", "antes366.sh"]
    )
    names += ["pesos/" + p.name for p in (HERE / "pesos").glob("*.npz")]
    assert sum(n.startswith("pesos/") for n in names) == 9
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in sorted(names)}


def verify():
    previous()
    if not __debug__ or json.loads(SEAL.read_text()) != manifest():
        raise ValueError("Sello inválido")


def analyze(path):
    from experto361 import MODEL
    from lector334r import analyze as baseline
    from observabilidad360 import visual
    from optica342 import capture
    from perfil361 import features
    from politica363 import policies
    from preparar355 import combine, raw
    from tejido343 import observation

    from inferir368 import compare_arms
    from red367 import input_data

    verify()
    prior = baseline(path)
    u = prior["334"]
    base = (
        {"t": float(u["t90"]), "at": float(u["at"]), "side": int(prior["side"])}
        if u
        else None
    )
    a = capture(path)
    if "reject" in a:
        return {k: base for k in MODES}, {}, a["reject"]
    z = combine([raw(observation(**a))])
    m = features(z)[0][0]
    old, info, _ = policies(
        base, m, visual(path, a["start"]), json.loads(MODEL.read_text())
    )
    inp = {
        k: input_data(z, d) for k, d in (("std", 0), ("minus", -0.65), ("plus", 0.65))
    }
    est = compare_arms(inp)
    return predict(
        {k: old[k] for k in MODES[:4]}, m, info, est["simple"][0][0], est["pares"][0][0]
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sellar", action="store_true")
    g.add_argument("--video", type=Path)
    args = ap.parse_args()
    if args.sellar:
        previous()
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    verify()
    if args.video:
        if not args.video.is_file():
            ap.error("Archivo ausente")
        try:
            decisions, _, why = analyze(args.video)
        except ValueError as exc:
            ap.exit(2, f"Sin lectura · {exc}\n")
        print("Investigación · retrospectivo")
        for key, title in zip(
            (*MODES[:4], "candidato"),
            ("334R", "352", "364", "364 estricta", "370"),
            strict=True,
        ):
            print(title, display(decisions[key]))
        print("Motivo", why)
