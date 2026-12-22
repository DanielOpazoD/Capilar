"""Lector de investigación. Decisión a los 9,9 s desde el inicio estimado de retirada."""

from functools import lru_cache
from pathlib import Path
import numpy as np
from rutas252 import ROOT, PRIOR, read
from estado import state
from color247 import obs
from contraste248 import summary
from contrafactual254 import evidence
from reloj255 import neural, design, apply
from regla250 import decide as previous
from regla256 import decide


@lru_cache(None)
def settings():
    return (
        dict(np.load(ROOT / "Modelo254.npz")),
        dict(np.load(ROOT / "Reloj255.npz")),
        read(ROOT / "Regla256.json"),
        read(PRIOR / "Regla250.json"),
    )


def batch(a):
    from inferir252 import detalle

    model, tree, rule, old = settings()
    c = evidence(a["profile"], model)
    z = neural(detalle(a["profile"]))
    center, x = design(a, z)
    clock = apply(x, tree)
    ok, date, add, q = decide(a, c, z, clock, center, rule)
    risk, confidence, light, quality, gap, agreement = rule["thresholds"]
    base, when, _, _ = previous(a, old)
    out = []
    for i, geom in enumerate(a["geom"]):

        def event(accept, t):
            if not geom or not accept[i]:
                return None
            onset = float(a["start"][i])
            return dict(t90=float(t[i]), onset=onset, at=onset + 9.9)

        why = (
            "geometría"
            if not geom
            else "adicional"
            if add[i]
            else "previa"
            if ok[i]
            else "veto previo"
            if a["veto"][i]
            else "seguimiento insuficiente"
            if not a["available"][i]
            else "cruce incierto"
            if q[i, 0] <= risk or q[i, 1] <= confidence
            else "cola ambigua"
            if q[i, 2] <= 0 or c[i, 1] <= gap
            else "meseta sin confirmar"
            if min(z[i, 7], a["ready"][i]) <= 0.5
            else "margen óptico"
            if a["rg"][i, 5] <= light or a["optical"][i, 5] <= 0
            else "desacuerdo temporal"
            if q[i, 3] <= quality or q[i, 4] >= agreement
            else "otras comprobaciones"
        )
        out.append(
            {
                "250": event(base, when),
                "256": event(ok, date),
                "via": why,
                "scores": [
                    round(float(v), 7)
                    for v in [
                        a["avg"][i],
                        z[i, 3],
                        z[i, 4],
                        z[i, 7],
                        c[i, 0],
                        c[i, 1],
                        q[i, 2],
                        q[i, 4],
                        a["rg"][i, 5],
                        a["ready"][i],
                    ]
                ],
            }
        )
    return out


def analyze(path):
    import torch
    from sello256 import verify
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
        return {"256": None, "via": r.get("route232", "registro insuficiente")}
    raw, start = registered(Path(path))
    if raw is None:
        return {"256": None, "via": "registro insuficiente"}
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
    return dict(batch(state(a, summary(raw)))[0], **{"244": tick})


def show(r):
    if not r["256"]:
        return "Sin cifra · " + r["via"]
    t = r["256"]["t90"]
    return "≥8 s" if t >= 8 else f"{t:.2f} s".replace(".", ",")


if __name__ == "__main__":
    from anatomia222 import c
    import argparse

    p = argparse.ArgumentParser(description="T90 experimental del pulpejo")
    p.add_argument("video", type=Path)
    path = p.parse_args().video
    try:
        times, _ = c.atlas80.decode(path)
        print("Investigación · Capilar 256")
        if not len(times) or times[-1] < 9.9:
            print("Sin cifra · Faltan 9,9 s de observación tras la retirada")
        else:
            print(show(analyze(path)))
    except (ValueError, FileNotFoundError) as err:
        p.exit(2, f"Sin cifra · {err}\n")
