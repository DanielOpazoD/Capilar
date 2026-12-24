"""Relectura auditada de un MP4 o MOV local desde los píxeles."""

import argparse
import json
from pathlib import Path

from verificar438 import HERE, digest
from verificar438 import verify as gpu

SEAL = HERE / "Sello442.json"


def manifest():
    files = [
        "../Ciclos432/Sello436.json",
        "../Ciclos432/Sello436R.json",
        "Plan.md",
        "Decision442.md",
        "lector442.py",
        "motor442.py",
        "politica442.py",
        "metricas442.py",
        "evaluar442.py",
        "auditoria442.py",
        "datos438.py",
        "inferir438.py",
        "trayectorias438.py",
        "train438.py",
        "verificar438.py",
        "Calibracion438.json",
        "nube/Nube.json",
        "nube/matrices.json",
        "Pesos441.npz",
        "observador441.py",
        "banco442.py",
        "simular442.sh",
        "Banco442b.json",
        "Pixeles442b.json",
        "pixeles442b.py",
        "entorno.sh",
    ]
    files += [f"nube/pesos/color{i}.json" for i in range(16)]
    return {k: digest(HERE / k) for k in files}


def verify():
    from lector436 import verify as old

    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 442 inválido")
    from confirmar436r import verify as rev

    rev()
    gpu()
    old()


def analyze(path):
    import cv2 as cv
    import torch
    from experto361 import MODEL
    from inferencia374 import batch, legacy
    from inferir368 import compare_arms
    from lector334r import analyze as baseline
    from motor436 import evaluate, neural
    from observabilidad360 import visual
    from optica342 import capture
    from perfil361 import features
    from politica363 import policies
    from preparar355 import combine, raw
    from red367 import input_data
    from tejido343 import observation

    verify()
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    prior = baseline(path)
    val = prior["334"]
    base = (
        {"t": float(val["t90"]), "at": float(val["at"]), "side": int(prior["side"])}
        if val
        else None
    )
    a = capture(path)
    if "reject" in a:
        why = a["reject"]
        movie = cv.VideoCapture(str(path))
        try:
            rate = movie.get(cv.CAP_PROP_FPS)
            frames = movie.get(cv.CAP_PROP_FRAME_COUNT)
            if rate > 0 and frames > 0 and frames / rate < 9.9:
                why += " · duración estimada insuficiente para la ventana de 9,90 s"
        finally:
            movie.release()
        if not base and ("retirada" in why or "ventana" in why or "breve" in why):
            from cortos381 import analyze as short

            try:
                q = short(path)
                why += " · recorte · " + q["estado"]
                if q.get("retirada_s") is not None:
                    why += f" · movimiento candidato en el segundo {q['retirada_s']:.2f} del video"
            except (ValueError, cv.error):
                why += " · recorte no evaluable"
        return None, why
    z = combine([raw(observation(**a))])
    m = features(z)[0][0]
    old, p, _ = policies(
        base, m, visual(path, a["start"]), json.loads(MODEL.read_text())
    )
    inp = {
        k: input_data(z, d) for k, d in [("std", 0), ("minus", -0.65), ("plus", 0.65)]
    }
    arms = compare_arms(inp)
    readings, e, _reason, _ = legacy(
        {
            "old": old,
            "m": m,
            "p": p,
            "simple": arms["simple"][0][0],
            "pares": arms["pares"][0][0],
        }
    )
    *history, pred, risk = neural(z, inp)
    out, decision, _prior_reason, audit = evaluate(
        readings,
        m,
        p,
        e,
        batch(inp)[0],
        *(block[0] for block in history),
        pred[0],
        risk[0],
    )
    import motor442

    signal = motor442.signals(z, inp, history[-1], [out["prev430"]], risk)[0]
    result, why, _ = motor442.decide(
        out["prev430"],
        out["final"],
        m,
        history[-1][0]["conjunto"],
        risk[0],
        audit["shared423"],
        audit["loss417"],
        signal,
    )
    return result["final"], why + " · 436 · " + decision


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sellar", action="store_true")
    group.add_argument("--video", type=Path)
    opt = parser.parse_args()
    if opt.sellar:
        from lector436 import verify as old

        old()
        gpu()
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    verify()
    if opt.video:
        if not opt.video.is_file():
            parser.error("Archivo ausente")
        v, reason = analyze(opt.video)
        text = "sin medición"
        if v:
            text = {0: "duración incierta", 1: "≥8 s"}.get(v["side"])
            if text is None:
                text = f"{v['t']:.2f} s"
        print("Investigación ·", text, "·", reason)
