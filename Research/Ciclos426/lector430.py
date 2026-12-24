"""Relectura auditada de un MP4 o MOV local desde los píxeles."""

import argparse
import json
from pathlib import Path

from verificar426 import HERE, digest
from verificar426 import verify as gpu

SEAL = HERE / "Sello430.json"


def manifest():
    files = [
        "Plan.md",
        "Decision430.md",
        "lector430.py",
        "politica430.py",
        "datos426.py",
        "../Ciclos420/Sello424.json",
        "ancla426.py",
        "reloj429.py",
        "factorial430.py",
        "pares430.py",
        "entrenar429.py",
        "especialista429.py",
        "historico426.py",
        "pixeles430b.py",
        "Pixeles430b.json",
        "auditoria430.py",
        "desarrollo430.py",
        "velocidad430.py",
        "diagnostico430.py",
        "inferir426.py",
        "train426.py",
        "motor430.py",
        "metricas430.py",
        "verificar426.py",
        "Calibracion426.json",
        "nube/Nube.json",
        "nube/matrices.json",
        "banco430.py",
        "simular430.sh",
        "entorno.sh",
        "../Ciclos396/Sello400.json",
        "../Ciclos396/inferir396.py",
        "evaluar430.py",
        "Banco430b.json",
    ]
    files.extend(
        p.name
        for pattern in ("*.npz", "*426.json", "*429.json")
        for p in HERE.glob(pattern)
    )
    files += [f"nube/pesos/color{i}.json" for i in range(16)]
    return {k: digest(HERE / k) for k in files}


def verify():
    from lector424 import verify as old

    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 430 inválido")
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

    from motor430 import evaluate, neural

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
        from lector424 import verify as old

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
