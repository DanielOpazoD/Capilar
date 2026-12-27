"""Decodificación individual y registro de la huella con la cadena de referencia 490."""

import json
from lector490 import verify


def extract(path):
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
        return {"reject": a["reject"]}, None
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

    from observar490 import local
    from evidencia495 import INPUT
    import inferir489

    signals, record = local(t, samples, r["surface"])
    if record != d:
        raise ValueError("Recentrado incoherente")
    tensor = fuse(x[0], c)
    raw = fuse(x[0], datos470.sample(samples))
    r.update(
        signals,
        clock=inferir489.predict(tensor[None])[0],
        fixed=inferir483.predict(raw[None])[0],
    )
    return {k: r[k] for k in INPUT}, tensor
