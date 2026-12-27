"""Archivo local de investigación. No envía el video ni usa la identidad del caso."""

import numpy as np
from datos174 import ROOT, read
from decision177 import combine, action, wait
from reloj178 import design, decide, interval
from inferencia174 import infer


def conclude(h, g, d, geom, starts, policy):
    a = design(h, g, d, policy["cal"])
    selected, dates, why = decide(a, policy["clock"])
    lo, hi = interval(a)
    output = []
    for i in range(len(h)):
        accept = bool(selected[i] and geom[i])
        when = float(dates[i])
        event = (
            dict(t90=when, at=float(starts[i]) + 9.9, onset=float(starts[i]))
            if accept
            else None
        )
        reason = (
            "geometría"
            if not geom[i]
            else "incertidumbre óptica"
            if not why["optical"][i]
            else "sin corroboración"
            if not accept
            else "apoyo adicional"
            if why["extension"][i]
            else "concordancia"
        )
        output.append(
            dict(
                event=event,
                reason=reason,
                prob=float(why["crossing"][i]),
                range90=[float(lo[i]), float(hi[i])],
                windowMass=float(why["conditional"][i]),
            )
        )
    return output


def analyze(path):
    from sello178 import verify
    from lector172 import verify as check
    from lector142 import review, optical
    from local142 import registered
    from anatomia163 import inspect
    from lector154 import Reader
    import torch

    verify()
    check()
    torch.set_num_threads(1)
    raw, start = registered(path)
    if raw is None:
        return dict(event=None, reason="sin seguimiento")
    x = optical(raw[None])
    x[:, :, :178] = 0
    geom = inspect(path)
    if not geom or not geom["accepted"]:
        return dict(event=None, reason="geometría")
    starts, old, repeated = review(path)
    if not np.array_equal(raw, repeated) or abs(start - starts[0]) > 1e-6:
        return dict(event=None, reason="registro inconsistente")
    prior = np.where(old["previous"], old["previousDate"], 0.0)
    strict = Reader().analyze(path)["event"]
    g = np.array([strict["t90"] if strict else 0.0])
    policy = read(ROOT / "Politica.json")
    d = infer(x)
    rec = conclude(prior, g, d, [True], starts, policy)[0]
    a = action(combine(d, policy["cal"]))
    pred, should = wait(a, policy["wait"])
    rec["esperaSimulada"] = should[0].tolist()
    rec["gananciaEstimada"] = pred[0].tolist()
    return rec


def display(rec):
    v = rec["event"]
    if v is None:
        return "Sin cifra · " + rec["reason"]
    return "≥8 s" if v["t90"] >= 8 else f"{v['t90']:.2f} s"


if __name__ == "__main__":
    from pathlib import Path
    import argparse, json

    p = argparse.ArgumentParser(description="Capilar 178 · solo investigación")
    p.add_argument("video", type=Path)
    p.add_argument("--diagnostico", action="store_true")
    args = p.parse_args()
    r = analyze(args.video)
    print("Investigación ·", display(r))
    if args.diagnostico:
        print(json.dumps(r, ensure_ascii=False, allow_nan=False))
