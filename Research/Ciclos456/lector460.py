"""Lector de investigación de un solo archivo, sin parámetros de la escena."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEAL = HERE / "Sello460.json"


def manifest():
    files = """Decision460.md politica460.py reloj460.py formar460.py Forma460.npz
    train458.py inferir458.py datos458.py nube/Nube.json nube/entrenar458.py nube/matrices.json
    combinar460.py desarrollo460.py banco460.py preparar460.py lector460.py evaluar460.py
    metricas460.py rastreo459.py mapa459.py optica460.py perdida458.py
    ../Ciclos450/Sello454.json ../Ciclos444/metricas448.py
    ../Ciclos444/preparar448.py""".split()
    files += [
        f"nube/pesos/color{i}.{ext}" for i in range(16) for ext in ("json", "npz")
    ]
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in files}


def verify():
    from lector454 import verify as old

    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 460 inválido")
    old()


def analyze(path):
    import cv2 as cv
    import torch
    from experto361 import MODEL
    from inferir368 import compare_arms
    from lector334r import analyze as baseline
    from observabilidad360 import visual
    from optica342 import capture
    from perfil361 import features
    from politica363 import policies
    from preparar355 import combine, raw
    from red367 import input_data
    from tejido343 import observation
    from preparar448 import prior
    import inferir448, percepcion446
    from politica448 import reader

    verify()
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    prev = baseline(path)
    v = prev["334"]
    base = (
        {"t": float(v["t90"]), "at": float(v["at"]), "side": int(prev["side"])}
        if v
        else None
    )
    a = capture(path)
    if "reject" in a:
        return dict(T90=None, visual=None, reason=a["reject"])
    z = combine([raw(observation(**a))])
    m = features(z)[0][0]
    old, p, _ = policies(
        base, m, visual(path, a["start"]), json.loads(MODEL.read_text())
    )
    inp = {
        k: input_data(z, d) for k, d in [("std", 0), ("minus", -0.65), ("plus", 0.65)]
    }
    arms = compare_arms(inp)
    row = dict(
        old=old,
        m=m,
        p=p,
        simple=arms["simple"][0][0],
        pares=arms["pares"][0][0],
        key=None,
        latent=None,
    )
    rows, x = prior(z, inp, [row])
    r = rows[0]
    r["net"] = inferir448.predict(x)[0]
    import optica451, inferir452, politica453

    r["448"] = reader(r)[0]
    r["opt"] = optica451.predict(path)["score"]
    r["new"] = inferir452.predict(x)[0]
    import inferir458, reloj460, rastreo459, politica460

    r["454"] = politica453.reader(r)[0]
    r["gpu"] = inferir458.predict(x)[0]
    r["shape"] = reloj460.apply(x)[0]
    r["track"] = rastreo459.predict(path, a)
    out, why = politica460.reader(r)
    return dict(
        T90=out,
        reason=why,
        tracking=r["track"],
        contrastError=r["gpu"]["error"],
        erasure=r["gpu"]["loss"],
        prior454=r["454"],
        previous=r["448"],
        compression=r["opt"],
        visual=percepcion446.predict(x)[0] if r["valid"] else None,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--video", type=Path)
    group.add_argument("--sellar", action="store_true")
    opt = parser.parse_args()
    if opt.sellar:
        from lector454 import verify as old

        old()
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    else:
        if not opt.video.is_file():
            parser.error("Archivo no encontrado")
        print(json.dumps(analyze(opt.video), allow_nan=False, ensure_ascii=False))
