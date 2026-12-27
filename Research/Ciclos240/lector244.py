"""Capilar 244 retrospectivo. Estimación experimental del tiempo desde la retirada."""

import argparse
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.special import expit
from rutas240 import ROOT, read
from preparar245 import previous, inputs
from verde240 import profile
from regla244 import combine
from meseta243 import signals, predict
from inferir242 import detalle


@lru_cache(None)
def settings():
    return read(ROOT / "Calibracion243.json"), read(ROOT / "Regla244.json")


def batch(a, v, p):
    # Ni metadatos del simulador ni nombres o etiquetas de vídeos entran en las decisiones.
    rule, thresholds = settings()
    f = signals(a, v, detalle(a["x"]))
    z = predict(f, rule)
    p = dict(p, admitted=a["admitted"])
    take, time, s, new = combine(f, z, p, thresholds)
    result = []
    for i, ok in enumerate(a["geom"]):
        start = float(a["start"][i])

        def event(allowed, t):
            return (
                dict(onset=start, at=start + 9.9, t90=float(t))
                if allowed and ok
                else None
            )

        why = (
            "geometría"
            if not ok
            else "adicional"
            if new[i]
            else "acuerdo"
            if take[i]
            else "veto previo"
            if a["admitted"][i]
            else "cruce incierto"
            if s[i, 0] <= thresholds["thresholds"][0]
            else "meseta incierta"
            if s[i, 1] <= thresholds["thresholds"][1]
            else "tiempo incierto"
            if s[i, 2] <= thresholds["thresholds"][2]
            else "discrepancia"
        )
        result.append(
            {
                "238": event(p["select238"][i], p["time238"][i]),
                "acuerdo": event(p["choose"][i], p["clock"][i]),
                "244": event(take[i], time[i]),
                "sinAjuste": event(take[i], a["base"][i] if new[i] else p["clock"][i]),
                "verde": event(v["ok"][i], v["green"][i]),
                "cola": event(v["tailok"][i], v["tail"][i]),
                "via": why,
                "riesgos": [round(float(v0), 7) for v0 in expit(z[i, :4])],
                "sensibilidad": round(float(f["sensitive"][i]), 6),
                "apoyos": int(f["vote"][i]),
                "margen": round(float(f["lower"][i]), 6),
            }
        )
    return result


def analyze(path):
    import torch
    from sello244 import verify
    from lector232 import analyze as previous_video
    from local142 import registered
    from datos186 import transform
    from atlas181 import detail

    torch.set_num_threads(1)
    verify()
    before = previous_video(Path(path))
    if "checks232" not in before:
        return {"244": None, "via": before.get("route232", "registro insuficiente")}
    raw, start = registered(Path(path))
    if raw is None:
        return {"244": None, "via": "registro insuficiente"}
    a = dict(
        **inputs([before]),
        x=transform(detail(raw[None])),
        geom=np.array([True]),
        start=np.array([start]),
    )
    return batch(a, profile(raw[None], a["base"]), previous(a))[0]


def show(row):
    if not row["244"]:
        return "Sin cifra · " + row["via"]
    t = row["244"]["t90"]
    return "≥8 s" if t >= 8 else f"{t:.2f} s".replace(".", ",")


if __name__ == "__main__":
    from anatomia222 import c

    arg = argparse.ArgumentParser(description="Capilar 244 · Investigación")
    arg.add_argument("video", type=Path)
    path = arg.parse_args().video
    try:
        times, _ = c.atlas80.decode(path)
        print("Investigación · T90 del cambio de color")
        print(
            show(analyze(path))
            if len(times) and times[-1] >= 9.9
            else "Sin cifra · Faltan 9,9 s de observación tras la retirada"
        )
    except (ValueError, FileNotFoundError) as err:
        arg.exit(2, f"Sin cifra · {err}\n")
