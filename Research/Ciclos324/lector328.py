"""Medición individual de investigación con la misma referencia de 244 y 316."""

from pathlib import Path

import numpy as np
from lector316 import batch as prior_batch

from regla328 import decide, parameters
from senal326 import OBS, evidence, optical


def missing():
    return {
        "244": None,
        "316": None,
        "328": None,
        "route": "sin registro",
        "sensors": {},
    }


def complete(a, observed):
    prior = [{k: r[k] for k in ("244", "316")} for r in observed]
    if len(prior) != len(a["profile"]):
        raise ValueError("Lotes incompatibles")
    z = evidence(optical(a))
    z["light"] = np.array([bool(r["244"]) and not r["316"] for r in prior], bool)
    for i, r in enumerate(prior):
        tick = r["244"]
        if bool(tick) != bool(z["admitted"][i]):
            raise ValueError("Referencia incompatible")
        if tick and abs(tick["t90"] - z["t"][i]) > 1e-5:
            raise ValueError("Fecha incompatible")
    z["t"] = np.array(
        [r["244"]["t90"] if r["244"] else z["t"][i] for i, r in enumerate(prior)], float
    )
    d = decide(z, parameters())
    records = []
    for i, r in enumerate(prior):
        ev = None
        if d["keep"][i]:
            onset = float(z["start"][i])
            tick = r["244"]
            ev = (
                dict(tick)
                if tick
                else {"t90": float(d["t"][i]), "onset": onset, "at": onset + 9.9}
            )
            ev.update(lo=float(d["lo"][i]), hi=float(d["hi"][i]))
            if not 0 <= ev["lo"] <= ev["t90"] <= ev["hi"] <= 9.9:
                raise ValueError("Intervalo inválido")
        s = {k: float(z[k][i]) for k in OBS}
        s.update({k: float(d[k][i]) for k in ("cross", "correct")})
        records.append({**r, "328": ev, "route": str(d["route"][i]), "sensors": s})
    return records


def batch(a, raw, paths, cache=False):
    observed = prior_batch(a, raw, paths, cache=cache)
    return complete(a, observed)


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

    from sello328 import verify

    p = argparse.ArgumentParser(description="T90 de investigación sobre el pulpejo")
    p.add_argument("video", type=Path)
    f = p.parse_args().video
    verify()
    if not f.is_file():
        p.error("Video ausente")
    try:
        result = analyze(f)
        event = result["328"]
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
