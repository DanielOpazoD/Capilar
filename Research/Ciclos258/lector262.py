"""Lector de investigación. Una decisión tras 9,9 s de observación de la retirada."""

from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.special import expit
from rutas258 import ROOT, read
from estado import state
from color247 import obs
from contraste248 import summary
from contrafactual254 import evidence as tail
from reloj255 import neural, design as former, apply
from lector256 import settings as previous
from regla256 import decide as before
from regiones259 import reconstruct
from proyeccion260 import extract, profile
from reloj260 import design, corrections
from riesgo261 import evidence, infer
from regla262 import decide


@lru_cache(None)
def settings():
    return (
        dict(np.load(ROOT / "Regiones259.npz")),
        dict(np.load(ROOT / "Eje260.npz")),
        dict(np.load(ROOT / "Reloj260.npz")),
        read(ROOT / "Riesgo261.json"),
        read(ROOT / "Regla262.json"),
    )


def predict(a, prior, z):
    regions, projection, clock, risk, rule = settings()
    raw, fixed = reconstruct(a["profile"], regions)
    y = extract(a["profile"], projection)
    x = design(a, raw, fixed, z, prior, y)
    d = dict(
        cv=corrections(x, clock),
        z=z,
        prior=prior,
        regions=np.column_stack([x[1][:, 6:9], x[2][:, 6:9]]),
        axis=profile(y, a["t"]),
    )
    q = infer(evidence(a, **d), risk)
    ok, date, add, veto, tests = decide(a, d, q, rule)
    return d, q, ok, date, add, veto, tests


def batch(a):
    from inferir252 import detalle as origin
    from inferir258 import detalle

    legacy, tree, rule, _ = previous()
    prior = neural(origin(a["profile"]))
    center, features = former(a, prior)
    base, when, _, _ = before(
        a, tail(a["profile"], legacy), prior, apply(features, tree), center, rule
    )
    z = neural(detalle(a["profile"]))
    d, q, ok, date, add, veto, tests = predict(a, prior, z)
    cv = d["cv"]
    scores = np.column_stack(
        [
            prior[:, 3],
            z[:, 3],
            z[:, 4],
            z[:, 7],
            d["axis"][:, 3],
            q[:, 3:5],
            cv[:, 3:5],
            cv[:, 1],
            a["t"],
            a["t"] + cv[:, 1],
            expit(q[:, 0]),
            expit(q[:, 2]),
            veto,
        ]
    )
    if not np.isfinite(scores).all():
        raise ValueError("Perfil no finito")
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
            else "refutación"
            if veto[i]
            else "adicional"
            if add[i]
            else "previa"
            if ok[i]
            else next(k for k, v in tests.items() if not v[i])
        )
        out.append(
            {
                "256": event(base, when),
                "262": event(ok, date),
                "via": why,
                "scores": [round(float(v), 7) for v in scores[i]],
            }
        )
    return out


def analyze(path):
    import torch
    from sello262 import verify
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
        return {"262": None, "via": r.get("route232", "registro insuficiente")}
    raw, start = registered(Path(path))
    if raw is None:
        return {"262": None, "via": "registro insuficiente"}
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
    if not r["262"]:
        return "Sin cifra · " + r["via"]
    t = r["262"]["t90"]
    return "≥8 s" if t >= 8 else f"{t:.2f} s".replace(".", ",")


if __name__ == "__main__":
    from anatomia222 import c
    import argparse

    p = argparse.ArgumentParser(description="T90 experimental del pulpejo")
    p.add_argument("video", type=Path)
    path = p.parse_args().video
    try:
        times, _ = c.atlas80.decode(path)
        print("Investigación · Capilar 262")
        if not len(times) or times[-1] < 9.9:
            print("Sin cifra · Faltan 9,9 s de observación tras la retirada")
        else:
            print(show(analyze(path)))
    except (ValueError, FileNotFoundError) as err:
        p.exit(2, f"Sin cifra · {err}\n")
