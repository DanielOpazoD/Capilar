"""Relectura auditada de un MP4 o MOV local desde los píxeles."""

import argparse
import json
from pathlib import Path

from verificar387 import HERE, digest
from verificar387 import verify as gpu

SEAL = HERE / "Sello388.json"


def manifest():
    files = [
        "Plan.md",
        "Decision387.md",
        "lector388.py",
        "politica387.py",
        "datos384.py",
        "inferir387.py",
        "verificar387.py",
        "metricas388.py",
        "Calibracion387.json",
        "nube/Nube.json",
        "nube/matrices.json",
        "banco384.py",
        "simular384.sh",
        "entorno.sh",
        "../Ciclos378/Sello382.json",
        "../Ciclos342/Luz342.json",
    ]
    files += [f"nube/pesos/color{i}.json" for i in range(16)]
    return {k: digest(HERE / k) for k in files}


def verify():
    from lector382 import verify as old

    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 388 inválido")
    gpu()
    old()


def analyze(path):
    import cv2 as cv
    import torch
    from datos378 import features as input_tensor
    from experto361 import MODEL
    from inferencia374 import batch, legacy
    from inferir368 import compare_arms
    from inferir379 import predict as prev
    from lector334r import analyze as baseline
    from observabilidad360 import visual
    from optica342 import capture
    from perfil361 import features
    from politica363 import policies
    from politica387 import evaluate
    from preparar355 import combine, raw
    from red367 import input_data
    from tejido343 import observation

    from inferir387 import predict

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
        return base, why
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
    obs = input_tensor(z, inp)
    extra = predict(obs)[0]
    out, decision, prior_reason = evaluate(
        readings, m, p, e, batch(inp)[0], prev(obs)[0], extra
    )
    return out["final"], decision + " · previo · " + prior_reason


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sellar", action="store_true")
    group.add_argument("--video", type=Path)
    opt = parser.parse_args()
    if opt.sellar:
        from lector382 import verify as old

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
