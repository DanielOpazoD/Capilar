"""Lector retrospectivo de investigación. T90 numérico interno, presentación limitada a ≥8 s."""

from functools import lru_cache
from pathlib import Path
import numpy as np
from rutas246 import ROOT, read
from color247 import reconstruct, obs
from contraste248 import summary
from coherencia249 import features, predict, nested
from reloj250 import design, apply
from regla250 import decide


@lru_cache(None)
def settings():
    with np.load(ROOT / "Bosque250.npz") as f:
        return (
            read(ROOT / "Color247.json"),
            read(ROOT / "Modelo249.json"),
            dict(f),
            read(ROOT / "Regla250.json"),
        )


def batch(d, ratio):
    from inferir250 import detalle

    color, model, tree, rule = settings()
    d = dict(d, color=reconstruct(d["fields"], color))
    f = features(d, ratio, detalle(d["x"]))
    f.update(cv=predict(f, model), tree=apply(design(d, f), tree))
    probabilities = nested(f["cv"])
    take, time, extra, s = decide(f, rule)
    out = []
    for i, geom in enumerate(d["geom"]):
        onset = float(d["start"][i])
        event = (
            dict(t90=float(time[i]), onset=onset, at=onset + 9.9)
            if take[i] and geom
            else None
        )
        p = probabilities[i]
        why = (
            "geometría"
            if not geom
            else "adicional"
            if extra[i]
            else "previa"
            if take[i]
            else "veto previo"
            if f["veto"][i]
            else "información óptica insuficiente"
            if not f["available"][i]
            else "cruce incierto"
            if s[i, 0] <= rule["thresholds"][0]
            or s[i, 1] <= rule["thresholds"][0] - 0.5
            else "margen óptico"
            if rule["thresholds"][2] >= 1 and ratio[i, 5] <= rule["thresholds"][2]
            else "desacuerdo o incertidumbre"
        )
        out.append(
            {
                "250": event,
                "via": why,
                "p": [round(float(v), 7) for v in p],
                "margen": round(float(ratio[i, 5]), 6),
                "cuadrantes": round(float(f["optical"][i, 8]), 6),
                "p244": d["risks244"][i, [0, 2]].tolist(),
            }
        )
    return out


def analyze(path):
    import torch
    from sello250 import verify
    from lector232 import analyze as video
    from local142 import registered
    from datos186 import transform
    from atlas181 import detail
    from preparar245 import inputs, previous
    from lector244 import batch as old
    from verde240 import profile

    torch.set_num_threads(1)
    verify()
    r = video(Path(path))
    if "checks232" not in r:
        return {"250": None, "via": r.get("route232", "registro insuficiente")}
    raw, start = registered(Path(path))
    if raw is None:
        return {"250": None, "via": "registro insuficiente"}
    a = dict(
        **inputs([r]),
        x=transform(detail(raw[None])),
        geom=np.array([True]),
        start=np.array([start]),
    )
    raw = raw[None].astype("e")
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
    return dict(batch(a, summary(raw))[0], **{"244": tick})


def show(r):
    if not r["250"]:
        return "Sin cifra · " + r["via"]
    t = r["250"]["t90"]
    return "≥8 s" if t >= 8 else f"{t:.2f} s".replace(".", ",")


if __name__ == "__main__":
    from anatomia222 import c
    import argparse

    p = argparse.ArgumentParser(description="T90 experimental del pulpejo")
    p.add_argument("video", type=Path)
    path = p.parse_args().video
    try:
        times, _ = c.atlas80.decode(path)
        print("Investigación · Capilar 250")
        if not len(times) or times[-1] < 9.9:
            print("Sin cifra · Faltan 9,9 s de observación tras la retirada")
        else:
            print(show(analyze(path)))
    except (ValueError, FileNotFoundError) as err:
        p.exit(2, f"Sin cifra · {err}\n")
