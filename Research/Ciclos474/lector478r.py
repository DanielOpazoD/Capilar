"""Interfaz de investigación independiente para el candidato posterior a la prueba inicial."""

import argparse
import json
from pathlib import Path
from lector478 import verify
from verificar478 import seal
from revision478 import revised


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
    import revision472, contacto474, oculto475, inferir477, politica478

    r["472R"] = revision472.revised(r)[0]
    r["contact"] = contacto474.predict(path, r["origin"], r["center"])
    r["hidden"] = oculto475.predict(r["surface"])
    r["long"] = inferir477.predict(datos470.sample(samples)[None])[0]
    seal()
    original = politica478.reader(r)[0]
    out, why = revised(r)
    return dict(
        T90=out,
        reason=why,
        original=original,
        prior=r["472R"],
        contact=r["contact"],
        hidden=r["hidden"],
        long=r["long"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lector 478R de investigación")
    parser.add_argument("--video", required=True, type=Path)
    args = parser.parse_args()
    if not args.video.is_file():
        parser.error("Archivo ausente")
    print(json.dumps(analyze(args.video), allow_nan=False, ensure_ascii=False))
