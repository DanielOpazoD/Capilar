"""Lector 316. Una toma, sin parámetros de cámara del generador ni etiquetas."""

from pathlib import Path

import numpy as np
from lector310 import batch as previous_batch

from regla316 import decide, intervals
from senal315 import evidence

PREVIOUS = ("244", "310", "via", "floor", "event", "large", "after", "miss", "priorP")


def missing():
    return {
        "244": None,
        "310": None,
        "316": None,
        "track": "ausente",
        "via": "sin registro",
        "prior": "sin registro",
    }


def batch(a, raw, paths, previous=None, cache=False):
    if {
        "g",
        "target",
        "T",
        "seed",
        "key",
        "negativeStop",
        "stable",
        "arm",
        "ceiling",
    }.intersection(a):
        raise ValueError("Se requiere una entrada sin etiquetas")
    n = len(a["profile"])
    if (
        not n
        or a["profile"].shape != (n, 38, 92)
        or raw.shape != (n, 39, 150, 4)
        or len(paths) != n
    ):
        raise ValueError("Lote inválido")
    if not np.isfinite(raw).all() or any(
        len(z) != n or not np.isfinite(z).all() for z in a.values()
    ):
        raise ValueError("Datos ausentes o no finitos")
    if (a["start"] < 0).any():
        raise ValueError("Inicio inválido")
    if previous is None:
        previous = previous_batch(a, raw)
    if len(previous) != n or any(
        {"T", "key", "seed", "target", "arm"} & set(r) for r in previous
    ):
        raise ValueError("Comparación no ciega")
    obs = evidence(a, paths, cache)
    result = decide(a, obs, previous)
    lo, hi = intervals(result["date"], result["scale"])
    records = []
    for i, (old, z) in enumerate(zip(previous, obs, strict=True)):
        if bool(old["244"]) != bool(a["admitted"][i]):
            raise ValueError("Decisión previa incompatible")
        if old["244"] and abs(old["244"]["t90"] - a["t"][i]) > 1e-5:
            raise ValueError("Fecha previa incompatible")
        ev = None
        if result["keep"][i]:
            onset = float(a["start"][i])
            t = float(result["date"][i])
            if not 0 <= lo[i] <= t <= hi[i] <= 9.9:
                raise ValueError("Intervalo inválido")
            ev = {
                "onset": onset,
                "at": onset + 9.9,
                "t90": t,
                "lo": float(lo[i]),
                "hi": float(hi[i]),
            }
        row = {
            "244": old["244"],
            "310": old["310"],
            "316": ev,
            "via": str(result["why"][i]),
            "prior": old["via"],
            **z,
        }
        row.update({k: bool(result[k][i]) for k in ["valid", "stable", "clear"]})
        records.append(row)
    return records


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

    from sello316 import verify

    p = argparse.ArgumentParser(description="T90 de investigación sobre el pulpejo")
    p.add_argument("video", type=Path)
    f = p.parse_args().video
    verify()
    if not f.is_file():
        p.error("Video ausente")
    try:
        result = analyze(f)
        event = result["316"]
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
