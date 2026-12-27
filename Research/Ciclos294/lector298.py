"""Lector de investigación 298. No modifica el resultado de la aplicación."""

import json
from pathlib import Path

import numpy as np
from regla298 import ROOT, decide, evidence


def missing(reason="sin registro"):
    return {"244": None, "298": None, "via": reason}


def batch(a, raw):
    n = len(a["profile"])
    if raw.shape != (n, 39, 150, 4) or a["profile"].shape != (n, 38, 92):
        raise ValueError("Dimensiones incorrectas")
    if not np.isfinite(raw).all() or any(
        len(z) != n or not np.isfinite(z).all() for z in a.values()
    ):
        raise ValueError("Entrada incompleta o no finita")
    if (a["start"] < 0).any():
        raise ValueError("Retirada no válida")
    geom = a["geom"].astype(bool)
    prior = a["admitted"].astype(bool)
    out = [missing("otros controles" if g else "geometría") for g in geom]
    ev = evidence(a, raw)
    if ev is None:
        return out
    keep, date, scale, why, _ = decide(a, ev)
    calibration = json.loads((ROOT / "Desarrollo298.json").read_text())["calibration"]
    for i in np.flatnonzero(geom & (prior | (why != "otros controles"))):
        t = float(date[i])
        onset = float(a["start"][i])
        event = {"t90": t, "onset": onset, "at": onset + 9.9}
        if prior[i] and t != a["t"][i]:
            raise ValueError("Fecha previa alterada")
        radius = float(
            scale[i] * calibration["late" if t >= 5.75 else "other"]["multiplier"]
        )
        rec = dict(event, lo=max(t - radius, 0.0), hi=min(t + radius, 9.9))
        out[i] = {
            "244": event if prior[i] else None,
            "298": rec if keep[i] else None,
            "via": str(why[i]),
            "proposal": float(a["t"][i]),
            **{k: z[i].tolist() for k, z in ev.items()},
        }
    return out


# Misma extracción de registros que en lector292.analyze.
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
    return batch(state(a, summary(raw)), raw)[0]


def show(t):
    return "≥8 s" if t >= 8 else f"{t:.2f} s".replace(".", ",")


if __name__ == "__main__":
    import argparse

    from sello298 import verify

    p = argparse.ArgumentParser(description="T90 de investigación sobre el pulpejo")
    p.add_argument("video", type=Path)
    f = p.parse_args().video
    verify()
    if not f.is_file():
        p.error("Video ausente")
    try:
        result = analyze(f)
        event = result["298"]
        if event is None:
            print("Sin cifra ·", result["via"])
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
