"""Candidato de investigación y sus comparadores en un único instante de decisión."""

from pathlib import Path
import numpy as np
from estado import state
from color247 import obs
from contraste248 import summary
from evidencia279 import test
from rutas282 import ROOT, PRIOR, read
from sesgo283 import design, adjust
from reconstruir284 import predict
from perfil282 import infer
from regla285 import assess, intervals
from functools import lru_cache
from regla280 import decide
from acuerdo264 import event as agreement


@lru_cache(None)
def settings():
    return (
        read(ROOT / "Regla285.json"),
        read(ROOT / "Intervalos285.json"),
        dict(np.load(ROOT / "Nivel283.npz")),
        dict(np.load(ROOT / "Retro284.npz")),
    )


def compute(m, v, n, traces=None):
    rule, calibration, bias, model = settings()
    d = design(m, v, n)
    d["adjust"], d["corrected"] = adjust(d, bias)
    z = predict(d, model)
    ok, date, tests, evidence = assess(m, v, n, d, z, rule)
    lo, hi = intervals(date, evidence[:, 2], calibration)
    if not np.all((lo <= date) & (date <= hi)):
        raise ValueError("Intervalo inválido")
    if traces is not None:
        traces.update(
            fused=d["fused"],
            corrected=d["corrected"],
            optical=v["color"],
            absolute=d["absolute"],
        )
    return ok, date, tests, evidence, lo, hi


def batch(a, raw, traces=None):
    if raw.shape != (len(a["profile"]), 39, 150, 4) or not np.isfinite(raw).all():
        raise ValueError("Retícula inválida")
    bundle, prior, ok274, date274 = test(a, raw)
    a = bundle["m"]["a"]
    ok280, date280, _, scores = decide(**bundle, rule=read(PRIOR / "Regla280.json"))
    ok, date, tests, evidence, lo, hi = compute(
        bundle["m"], bundle["v"], infer(a["profile"]), traces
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
            else "previa"
            if a["admitted"][i]
            else "adicional"
            if ok[i]
            else next(k for k, v in tests.items() if not v[i])
        )
        row = {
            "256": event(a["from256"], prior),
            "262": event(a["from262"], a["proposed"]),
            "268": event(bundle["m"]["ok268"], bundle["m"]["time268"]),
            "274": event(ok274, date274),
            "280": event(ok280, date280),
            "286": event(ok, date),
            "retro": [round(float(v), 7) for v in evidence[i]],
            "via": why,
            "scores": [round(float(v), 7) for v in scores[i]],
        }
        row["264"] = agreement(row)
        if row["286"]:
            row["286"].update(lo=float(lo[i]), hi=float(hi[i]))
        out.append(row)
    return out


def analyze(path):
    import torch
    from sello286 import verify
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
        return {"286": None, "via": r.get("route232", "registro insuficiente")}
    raw, start = registered(Path(path))
    if raw is None:
        return {"286": None, "via": "registro insuficiente"}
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
    return dict(batch(state(a, summary(raw)), raw)[0], **{"244": tick})


def show(r):
    if not r["286"]:
        return "Sin cifra · " + r["via"]
    t = r["286"]["t90"]
    if t >= 8:
        return "≥8 s"
    hi = "≥8" if r["286"]["hi"] >= 8 else f"{r['286']['hi']:.2f}"
    return (
        f"{t:.2f} s · intervalo experimental de {r['286']['lo']:.2f} a {hi} s".replace(
            ".", ","
        )
    )


if __name__ == "__main__":
    from anatomia222 import c
    import argparse

    p = argparse.ArgumentParser(description="T90 experimental del pulpejo")
    p.add_argument("video", type=Path)
    path = p.parse_args().video
    try:
        times, _ = c.atlas80.decode(path)
        print("Investigación · Capilar 286")
        if not len(times) or times[-1] < 9.9:
            print("Sin cifra · Faltan 9,9 s de observación tras la retirada")
        else:
            print(show(analyze(path)))
    except (ValueError, FileNotFoundError) as err:
        p.exit(2, f"Sin cifra · {err}\n")
