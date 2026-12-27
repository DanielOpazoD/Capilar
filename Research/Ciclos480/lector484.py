"""Lector experimental de un MP4, con verificación de la cadena y sin etiquetas."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEAL = HERE / "Sello484.json"


def manifest():
    files = """Decision484.md politica484.py lector484.py banco484.py extension484.py
    combinar483.py evaluar484.py metricas484.py preparar484.py optica484.py
    historico484.py contacto484.py mapas484.py lote480.py trayectoria480.py huella481.py
    recentrar481.py oculto482.py datos483.py inferir483.py train483.py
    nube/Nube.json nube/matrices.json nube/entrenar483.py
    ../Ciclos474/Sello478.json ../Ciclos474/SelloRevision478.sha256
    ../Ciclos474/metricas478.py ../Ciclos474/revision478.py ../Ciclos474/verificar478.py
    ../Ciclos468/metricas472.py ../Ciclos456/metricas460.py ../Ciclos444/metricas448.py""".split()
    files.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(16) for ext in ("json", "npz")
    )
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in files}


def chain():
    from lector478 import verify as old
    from verificar478 import seal

    old()
    seal()


def verify():
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 484 inválido")
    chain()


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
    import inferir448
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
    import inferir458, reloj460, politica460, centro462, inferir464, politica465
    from revision460 import safeguard

    r["454"] = politica453.reader(r)[0]
    r["gpu"] = inferir458.predict(x)[0]
    r["shape"] = reloj460.apply(x)[0]
    import superficie468, relojes469, datos470, inferir471

    summary, samples = centro462.extract(path, a)
    detail = superficie468.combine(summary, samples)
    r.update(detail)
    r["regional"] = relojes469.predict(r["surface"])
    r["spatial"] = inferir471.predict(datos470.sample(samples)[None])[0]
    r["track"] = r["center"]["track"]
    r["460"] = politica460.reader(r)[0]
    r["460R"] = safeguard(r["460"], r["454"], r["gpu"]["error"])
    r["deep"] = inferir464.predict(x)[0]
    r["466"] = politica465.reader(r)[0]
    r["466S"] = politica465.reader(r, adjust=False)[0]
    import revision472, contacto474, oculto475, inferir477

    r["472R"] = revision472.revised(r)[0]
    r["contact"] = contacto474.predict(path, r["origin"], r["center"])
    r["hidden"] = oculto475.predict(r["surface"])
    r["long"] = inferir477.predict(datos470.sample(samples)[None])[0]
    import revision478, trayectoria480, combinar483, inferir483, politica484
    from datos483 import fuse

    r["478R"] = revision478.revised(r)[0]
    t = trayectoria480.predict(path, r["origin"], r["center"])
    d, h, b, c = combinar483.signals(t, samples, r["surface"])
    y = inferir483.predict(fuse(x[0], c)[None])[0]
    r.update(trajectory=t, recenter=d, occlusion=h, stationary=b, boundary=y)
    result, reason = politica484.reader(r)
    return dict(
        T90=result,
        reason=reason,
        prior=r["478R"],
        trajectory=t,
        recenter=d,
        occlusion=h,
        boundary=y,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Capilar 484 · investigación")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--video", type=Path)
    group.add_argument("--sellar", action="store_true")
    opt = parser.parse_args()
    if opt.sellar:
        chain()
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    else:
        if not opt.video.is_file():
            parser.error("Archivo no encontrado")
        print(json.dumps(analyze(opt.video), allow_nan=False, ensure_ascii=False))
