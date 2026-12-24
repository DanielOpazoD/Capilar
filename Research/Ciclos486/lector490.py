"""Lectura independiente por vídeo y comprobación de todos los archivos congelados."""

import argparse, json
from hashlib import sha256
from pathlib import Path

from rutas490 import HERE

SEAL = HERE / "Sello490.json"


def manifest():
    files = """Plan486.md Sello486.sha256 Decision490.md correccion486.py
    rutas490.py banco490.py mapas490.py optica490.py contacto490.py trayectoria490.py
    preparar490.py historico490.py historico486.py estabilidad487.py luz488.py observar490.py
    datos489.py train489.py inferir489.py politica490.py lector490.py
    evaluar490.py metricas490.py nube/matrices.json nube/entrenar489.py nube/Nube.json
    ../Ciclos480/Sello484.json ../Ciclos480/SelloRevision484.sha256
    ../Ciclos480/fijo484.py ../Ciclos480/politica484.py ../Ciclos480/revision484.py
    ../Ciclos480/metricas484.py ../Ciclos480/lector484r.py ../Ciclos480/recentrar481.py
    ../Ciclos474/metricas478.py ../Ciclos468/metricas472.py ../Ciclos456/metricas460.py
    ../Ciclos444/metricas448.py""".split()
    files.extend(
        f"nube/pesos/color{i}.{ext}" for i in range(16) for ext in ("json", "npz")
    )
    return {path: sha256((HERE / path).read_bytes()).hexdigest() for path in files}


def chain():
    from lector484 import verify as prev
    from verificar484 import seal

    prev()
    seal()
    for line in (HERE / "Sello486.sha256").read_text().splitlines():
        expected, path = line.split()
        if sha256((HERE / path).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Prueba de tiempo modificada en {path}")


def verify():
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 490 inválido")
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
    import revision478, trayectoria480, combinar483, inferir483
    from datos483 import fuse

    r["478R"] = revision478.revised(r)[0]
    t = trayectoria480.predict(path, r["origin"], r["center"])
    d, h, b, c = combinar483.signals(t, samples, r["surface"])
    y = inferir483.predict(fuse(x[0], c)[None])[0]
    r.update(trajectory=t, recenter=d, occlusion=h, stationary=b, boundary=y)
    from correccion486 import versions
    from observar490 import local
    from politica490 import reader, timing
    import inferir489

    versions(r)
    signals, record = local(t, samples, r["surface"])
    assert record == d
    r.update(signals, clock=inferir489.predict(fuse(x[0], c)[None])[0])
    result, reason = reader(r)
    return dict(
        T90=result,
        reason=reason,
        prior=r["478R"],
        previous=r["484R"],
        fixed=r["486"],
        tuned=timing(r),
        trajectory=t,
        recenter=d,
        stability=r["stability"],
        local=r["local"],
        clock=r["clock"],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Capilar 490 · investigación")
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--video", type=Path)
    choice.add_argument("--sellar", action="store_true")
    options = p.parse_args()
    if options.sellar:
        chain()
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    else:
        if not options.video.is_file():
            p.error("Archivo no encontrado")
        print(json.dumps(analyze(options.video), allow_nan=False, ensure_ascii=False))
