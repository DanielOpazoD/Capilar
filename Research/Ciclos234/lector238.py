"""Lector retrospectivo de investigación. Ni la imagen geométrica ni el horizonte son T90."""

from pathlib import Path
import numpy as np
from persistencia234 import DELAYS
from regla238 import predict
from preparar239 import inputs

FIXED = ("f25", "f50", "f100")


def batch(a):
    from inferir236 import infer

    net = infer(a["x"])
    take, when, u, fixed, z = predict(a, net)
    out = []
    for i, ok in enumerate(a["geom"]):
        start = float(a["start"][i])
        event = dict(onset=start, at=start + 9.9, t90=float(when[i]))
        chosen = bool(ok and take[i])
        k = int(u["k"][i])
        route = (
            "geometría"
            if not ok
            else ("conservada" if a["c"][i] else "adicional")
            if chosen
            else "posible detención"
            if a["c"][i]
            else "sin ventana"
            if k < 0
            else "sin confirmación"
            if u["score"][i] <= -0.25
            else "cruce incierto"
            if not u["guard"][i]
            else "tiempo incierto"
        )
        alt = {
            label: event if ok and fixed[i, j] else None
            for j, label in enumerate(FIXED)
        }
        out.append(
            {
                "238": event if chosen else None,
                **alt,
                "route238": route,
                "horizon": float(DELAYS[k]) if k >= 0 else None,
                "candidate": float(a["base"][i]),
                "estimate": float(when[i]),
                "safety": float(u["safety"][i]),
                "quality": float(u["quality"][i]),
                "tests": z[i].tolist(),
            }
        )
    return out


def analyze(path):
    import torch
    from lector232 import analyze as previous
    from local142 import registered
    from atlas181 import detail
    from datos186 import transform
    from sello238 import verify

    verify()
    torch.set_num_threads(1)
    prior = previous(path)
    if "checks232" not in prior:
        return prior | {
            "238": None,
            "route238": prior.get("route232", "registro insuficiente"),
        }
    raw, start = registered(path)
    if raw is None:
        return prior | {"238": None, "route238": "registro irreproducible"}
    a = inputs([prior])
    a.update(
        x=transform(detail(raw[None])), geom=np.ones(1, bool), start=np.array([start])
    )
    return prior | batch(a)[0]


def display(row):
    q = row.get("238")
    if not q:
        return "Sin cifra · " + row["route238"]
    return "≥8 s" if q["t90"] >= 8 else ("%.2f s" % q["t90"]).replace(".", ",")


if __name__ == "__main__":
    from anatomia222 import c
    from anatomia228 import describe, choose
    import argparse

    p = argparse.ArgumentParser(description="Capilar 238 de investigación")
    p.add_argument("video", type=Path)
    args = p.parse_args()
    try:
        t, x = c.atlas80.decode(args.video)
        r = (
            analyze(args.video)
            if t[-1] >= 9.9
            else {"route238": "duración insuficiente"}
        )
        print("Investigación · T90 del color del pulpejo")
        print(display(r))
        if r.get("238"):
            print("Lectura retrospectiva con 9,9 s de observación.")
        else:
            z = describe(t, x)
            if choose(z):
                print("Posible retirada en el segundo %.3f del archivo." % z["t"])
            print(
                "Graba en vertical, con 1–2 s de reposo antes de la presión y al menos 10 s inmóviles tras soltar."
            )
    except (ValueError, FileNotFoundError) as exc:
        p.exit(2, "Sin cifra · " + str(exc) + "\n")
