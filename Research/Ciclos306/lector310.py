"""Lector de investigación 310. No modifica el resultado de la aplicación."""

from pathlib import Path

import numpy as np
from riesgo303 import risks
from senales301 import evidence

from archivo311 import selected
from regla309 import choose, intervals
from senales308 import evidence as motion


def missing(reason="sin registro"):
    return {"244": None, "310": None, "via": reason}


def batch(a, raw, precomputed=None, diagnostics=False, legacy=None):
    if {"g", "target", "T", "seed", "key", "negativeStop", "stable"}.intersection(a):
        raise ValueError("Se requiere una entrada sin etiquetas")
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
    if n == 0:
        return out
    mask = selected(a)
    if not mask.any() and not diagnostics:
        return out
    e = (
        precomputed
        if precomputed is not None
        else motion(a["profile"], raw, None if diagnostics else mask)
    )
    if legacy is None:
        if mask.any():
            computed = evidence(a["profile"][mask], raw[mask])
            legacy = {}
            for k, v in computed.items():
                arr = np.zeros(n, dtype=v.dtype)
                arr[mask] = v
                legacy[k] = arr
        else:
            # Para el diagnóstico de lotes donde no hay propuestas, se requieren los campos auxiliares.
            legacy = evidence(a["profile"], raw)
    risk = risks(a, legacy)
    keep, date, scale, why, _stages = choose(a, e, legacy, risk)
    assert not np.any(keep & ~mask)
    lo, hi = intervals(date, scale)
    for i in np.flatnonzero(geom & (mask | diagnostics)):
        t = float(date[i])
        onset = float(a["start"][i])
        event = {"t90": t, "onset": onset, "at": onset + 9.9}
        if prior[i] and t != a["t"][i]:
            raise ValueError("Fecha previa alterada")
        rec = dict(event, lo=float(lo[i]), hi=float(hi[i]))
        if keep[i] and not 0 <= lo[i] <= t <= hi[i] <= 9.9:
            raise ValueError("Intervalo inválido")
        out[i] = {
            "244": event if prior[i] else None,
            "310": rec if keep[i] else None,
            "via": str(why[i]),
            "proposal": float(a["t"][i]),
            **{k: float(z[i]) for k, z in e.items()},
            **{
                k: float(risk[k][i])
                for k in ("joint", "miss", "event", "after", "large")
                if mask[i]
            },
            "priorP": float(legacy["prob"][i]) if mask[i] else None,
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
    from trayectoria306 import decompose, trace

    with trace() as tracks:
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
    result = batch(state(a, summary(raw)), raw)[0]
    if tracks:
        kin = decompose(**tracks)
        result["tracking"] = {
            "support": float(np.median(kin["support"])),
            "localChange": float(np.median(np.linalg.norm(kin["local"], axis=2))),
            "globalChange": float(
                np.median(np.linalg.norm(kin["pose"] - kin["pose"][:1], axis=2))
            ),
        }
    return result


def show(t):
    return "≥8 s" if t >= 8 else f"{t:.2f} s".replace(".", ",")


if __name__ == "__main__":
    import argparse

    from sello310 import verify

    p = argparse.ArgumentParser(description="T90 de investigación sobre el pulpejo")
    p.add_argument("video", type=Path)
    f = p.parse_args().video
    verify()
    if not f.is_file():
        p.error("Video ausente")
    try:
        result = analyze(f)
        event = result["310"]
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
