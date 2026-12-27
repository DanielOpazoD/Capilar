"""Lector retrospectivo de investigación y verificación de dependencias."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from lector352 import show
from lector358r import verify as prior
from preparar355 import combine, raw

from experto361 import MODEL
from observabilidad360 import HERE, visual
from perfil361 import features
from politica363 import policies

SEAL = HERE / "Sello364.json"


def signatures():
    files = (
        "Plan.md",
        "Decision.md",
        "Prueba362.md",
        "entorno.sh",
        "escena.sh",
        "banco360.py",
        "capturar360.py",
        "observabilidad360.py",
        "desarrollo361.py",
        "historia361.py",
        "experto361.py",
        "perfil361.py",
        "Modelos361.json",
        "auditar362.py",
        "Auditoria362.json",
        "factorial362.py",
        "politica363.py",
        "lector364.py",
        "../Ciclos354/Sello358R.json",
    )
    return {f: sha256((HERE / f).read_bytes()).hexdigest() for f in files}


def verify():
    prior()
    if not __debug__ or signatures() != json.loads(SEAL.read_text()):
        raise ValueError("El sello 364 no coincide")


def analyze(path):
    from lector334r import analyze as baseline
    from optica342 import capture
    from tejido343 import observation

    d = baseline(path)
    u = d["334"]
    base = (
        {"t": float(u["t90"]), "at": float(u["at"]), "side": int(d["side"])}
        if u
        else None
    )
    a = capture(path)
    if "reject" in a:
        from politica363 import MODES

        return {k: base for k in MODES}, None, a["reject"]
    values, _ = features(combine([raw(observation(**a))]))
    quality = visual(path, a["start"])
    return policies(base, values[0], quality, json.loads(MODEL.read_text()))


def display(v):
    if v and v["t"] is None:
        if v["side"] != 1:
            raise ValueError("Categoría inválida")
        return "≥8 s · solo categoría"
    return show(v)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--sellar", action="store_true")
    group.add_argument("--video", type=Path)
    args = ap.parse_args()
    if args.sellar:
        prior()
        with SEAL.open("x") as f:
            f.write(json.dumps(signatures(), indent=2) + "\n")
    verify()
    if args.video:
        if not args.video.is_file():
            ap.error("Video ausente")
        try:
            decisions, _, why = analyze(args.video)
        except ValueError as e:
            ap.exit(2, f"Sin lectura · {e}\n")
        print("Investigación · análisis retrospectivo")
        for k, v in zip(
            ("base", "mezcla", "revision", "principal"),
            ("334R", "352", "358R", "364"),
            strict=True,
        ):
            print(v, "·", display(decisions[k]))
        print("Decisión 364 ·", why)
