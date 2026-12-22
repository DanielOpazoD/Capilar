"""Decisión sobre una sola toma. Se mantienen las entradas del lector congelado de 316."""

from pathlib import Path

import numpy as np
from lector316 import batch as prior_batch
from lector316 import missing as prior_missing

from regla322 import decide
from senal321 import KEEP, evidence


def missing():
    old = prior_missing()
    return {**old, "322": None, "route": "sin registro", "sensors": {}}


def sanitize(row):
    return {k: row.get(k) for k in KEEP}


def complete(profiles, paths, observed):
    prior = [sanitize(r) for r in observed]
    signals = evidence(profiles, prior, paths)
    results = []
    for r, s in zip(prior, signals, strict=True):
        event, reason = decide(r, s)
        results.append({**r, "322": event, "route": reason, "sensors": s})
    return results


def batch(a, raw, paths, cache=False):
    observed = prior_batch(a, raw, paths, cache=cache)
    return complete(a["profile"], paths, observed)


def analyze(path):
    import torch
    from atlas181 import detail
    from color247 import obs
    from contraste248 import summary
    from datos186 import transform
    from estado import state
    from lector232 import analyze as video
    from lector244 import batch as old
    from local142 import registered
    from preparar245 import inputs, previous
    from verde240 import profile

    torch.set_num_threads(1)
    r = video(Path(path))
    absent = missing()
    if "checks232" not in r:
        return absent
    raw, start = registered(Path(path))
    if raw is None:
        return absent
    raw = raw[None].astype("e")
    a = dict(
        **inputs([r]),
        x=transform(detail(raw)),
        geom=np.array([True]),
        start=np.array([start]),
    )
    v = profile(raw, a["base"])
    p = previous(a)
    b = old(a, v, p)[0]
    tick = b["244"]
    fields, aux = obs(raw)
    a.update(
        pred244=np.array([bool(tick)]),
        date244=np.array([tick["t90"]]) if tick else a["base"],
        q238=p["tests"],
        green=v["margin"],
        quality=v["available"],
        fields=fields,
        aux=aux,
        risks244=np.array([b["riesgos"]]),
    )
    return batch(state(a, summary(raw)), raw, [Path(path)])[0]


def show(t):
    return "≥8 s" if t >= 8 else f"{t:.2f} s".replace(".", ",")


if __name__ == "__main__":
    import argparse

    from sello322 import verify

    p = argparse.ArgumentParser(description="T90 de investigación sobre el pulpejo")
    p.add_argument("video", type=Path)
    f = p.parse_args().video
    verify()
    if not f.is_file():
        p.error("Video ausente")
    try:
        result = analyze(f)
        event = result["322"]
        if event is None:
            print("Sin cifra ·", result["route"])
        else:
            print(
                "T90 experimental ·",
                show(event["t90"]),
                "· intervalo",
                show(event["lo"]),
                "a",
                show(event["hi"]),
            )
    except ValueError as exc:
        p.exit(2, f"Sin cifra · {exc}\n")
