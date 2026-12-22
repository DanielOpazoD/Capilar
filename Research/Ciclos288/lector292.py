"""T90 experimental sobre los mismos registros y relojes congelados que 286."""

import json
from pathlib import Path

import numpy as np
from evidencia279 import test
from lector286 import compute
from perfil282 import infer

from ajuste289 import ROOT
from persistencia290 import evidence
from regla291 import choose, intervals


def batch(inputs, raw):
    if raw.shape != (len(inputs["profile"]), 39, 150, 4) or not np.isfinite(raw).all():
        raise ValueError("Registro no válido")
    bundle = test(inputs, raw)[0]
    a = bundle["m"]["a"]
    ok, date, tests, r, _, _ = compute(bundle["m"], bundle["v"], infer(a["profile"]))
    prior = a["admitted"].astype(bool)
    geom = a["geom"].astype(bool)
    # Las tomas bloqueadas por controles que se conservan no necesitan árboles.
    possible = np.logical_and.reduce(
        [v for k, v in tests.items() if k != "respaldo regional insuficiente"]
    )
    idx = np.flatnonzero(geom & (prior | possible))
    out = [
        {
            "244": None,
            "286": None,
            "292": None,
            "via": "geometría" if not g else "otros controles",
        }
        for g in geom
    ]
    if not len(idx):
        return out
    ev = evidence(raw[idx])
    t = date[idx]
    keep, why, times = choose(
        ok[idx], t, {k: v[idx] for k, v in tests.items()}, r[idx], prior[idx], ev
    )
    calibration = json.loads((ROOT / "Desarrollo291.json").read_text())["calibration"]
    lo, hi = intervals(t, r[idx], times, why, calibration)
    for j, i in enumerate(idx):
        onset = float(a["start"][i])
        event = {"t90": float(t[j]), "onset": onset, "at": onset + 9.9}
        if prior[i] and (not ok[i] or t[j] != a["t"][i]):
            raise ValueError("Se alteró la fecha anterior")
        out[i] = {
            "244": event if prior[i] else None,
            "286": event if ok[i] else None,
            "292": dict(event, lo=float(lo[j]), hi=float(hi[j])) if keep[j] else None,
            "via": str(why[j]),
            "crossings": times[j].tolist(),
            "movement": float(ev["drift"][j]),
            "votes": int(ev["votes"][j]),
            "checks": [ev[k + "_checks"][j].tolist() for k in ("falange", "halo")],
            "score": float(r[i, 19]),
            "proposal": float(t[j]),
        }
    return out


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
    missing = {"244": None, "286": None, "292": None, "via": "sin registro"}
    if "checks232" not in r:
        return missing
    raw, start = registered(Path(path))
    if raw is None:
        return missing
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


if __name__ == "__main__":
    import argparse

    from sello292 import verify

    p = argparse.ArgumentParser(description="Investigación sobre color del pulpejo")
    p.add_argument("video", type=Path)
    f = p.parse_args().video
    verify()
    if not f.is_file():
        p.error("Video ausente")
    try:
        result = analyze(f)
        event = result["292"]
        if event is None:
            print("Sin cifra ·", result["via"])
        else:

            def show(x):
                return "≥8 s" if x >= 8 else f"{x:.2f} s".replace(".", ",")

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
