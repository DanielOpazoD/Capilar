"""Relectura auditada de un MP4 o MOV local desde los píxeles."""

import argparse
import json
from pathlib import Path

from verificar432 import HERE, digest
from verificar432 import verify as gpu

SEAL = HERE / "Sello436.json"


def manifest():
    files = [
        "../Ciclos426/Sello430.json",
        "Plan.md",
        "Decision436.md",
        "lector436.py",
        "evaluar436.py",
        "motor436.py",
        "metricas436.py",
        "auditoria436.py",
        "politica436.py",
        "entorno.sh",
        "datos432.py",
        "historico432.py",
        "train432.py",
        "inferir432.py",
        "verificar432.py",
        "espacio433.py",
        "reloj435.py",
        "desarrollo436.py",
        "Calibracion432.json",
        "Pesos433.npz",
        "Pesos435.npz",
        "Banco436b.json",
        "Pixeles436b.json",
        "banco436.py",
        "simular436.sh",
        "pixeles436b.py",
        "nube/Nube.json",
        "nube/matrices.json",
    ]
    files += [f"nube/pesos/color{i}.json" for i in range(16)]
    return {k: digest(HERE / k) for k in files}


def verify():
    from lector430 import verify as old

    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 436 inválido")
    gpu()
    old()


def analyze(path):
    import cv2 as cv
    import torch
    from experto361 import MODEL
    from inferencia374 import batch, legacy
    from inferir368 import compare_arms
    from lector334r import analyze as baseline
    from observabilidad360 import visual
    from optica342 import capture
    from perfil361 import features
    from politica363 import policies
    from preparar355 import combine, raw
    from red367 import input_data
    from tejido343 import observation

    from motor436 import evaluate, neural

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
    out, decision, prior_reason, _ = evaluate(
        readings,
        m,
        p,
        e,
        batch(inp)[0],
        *(block[0] for block in history),
        pred[0],
        risk[0],
    )
    return out["final"], decision + " · previo · " + prior_reason


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sellar", action="store_true")
    group.add_argument("--video", type=Path)
    opt = parser.parse_args()
    if opt.sellar:
        from lector430 import verify as old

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
