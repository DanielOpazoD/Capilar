"""Aplicación retrospectiva de las políticas congeladas a películas individuales."""

import numpy as np
from datos192 import ROOT, read
from datos186 import transform
from inferir189 import infer as prior_infer
from lector190 import emit as prior_emit
from inferir195 import infer
from curvas194 import reconstruct, NAMES
from fusion196 import inputs, decide


def emit(a, x, geometry, starts):
    z, err = prior_infer(x)
    rows = prior_emit(a, z, err, geometry, starts)
    pred = infer(x)
    phy, y, sd, fit, model = reconstruct(x)
    policy = read(ROOT / "Politica.json")
    for mode, name in [
        ("noShape", "sinCurvas"),
        ("noTrust", "sinConfianza"),
        ("full", "196"),
    ]:
        d = inputs(a, z, err, phy, pred, mode)
        take, t, s = decide(d, policy[mode])
        for i, r in enumerate(rows):
            r[name] = (
                dict(t90=float(t[i]), at=float(starts[i]) + 9.9, onset=float(starts[i]))
                if geometry[i] and take[i]
                else None
            )
    for i, r in enumerate(rows):
        r["route196"] = (
            "geometría"
            if not geometry[i]
            else "abstención"
            if not r["196"]
            else "178"
            if r["178"]
            else "182"
            if r["182"]
            else "190"
            if r["190"]
            else "nueva"
        )
        r["rawDate"] = float(d["base"][i])
        r["quality"] = float(d["quality"][i])
        r["risks"] = s[i].tolist()
        r["family"] = NAMES[model[i]]
        r["physical"] = phy[i].tolist()
        r["curves"] = np.stack([y[i], sd[i], fit[i]]).round(6).tolist()
        r["predictions"] = pred[i].tolist()
    return rows


def process(raw, x, h, g, start):
    from datos180 import baseline, views
    from inferencia174 import infer as old, neural
    from mascara181 import clean
    from fisica176 import infer as particle
    from atlas181 import detail
    from inferir183 import add, infer as net183

    a = baseline(h, g, old(x))
    safe = clean(raw)
    a["clean"] = 0.5 * (neural(safe)["n"][:, -1] + particle(safe)[:, -1])
    dense = detail(raw)
    a["signal"] = views(dense)
    add(a, net183(dense))
    return emit(a, transform(dense), [True] * len(x), start)


def analyze(path):
    import torch
    from sello196 import verify
    from lector172 import verify as older
    from lector142 import review, optical
    from local142 import registered
    from anatomia163 import inspect
    from lector154 import Reader

    verify()
    older()
    torch.set_num_threads(1)

    def decline(reason):
        return dict.fromkeys(
            ["178", "mediana", "180", "181", "182", "184", "190", "196"]
        ) | dict(route196=reason)

    raw, start = registered(path)
    if raw is None:
        return decline("sin seguimiento")
    geom = inspect(path)
    if not geom or not geom["accepted"]:
        return decline("geometría")
    starts, old, repeated = review(path)
    if not np.array_equal(raw, repeated) or abs(start - starts[0]) > 1e-6:
        return decline("no reproducible")
    h = np.where(old["previous"], old["previousDate"], 0.0)
    strict = Reader().analyze(path)["event"]
    g = np.array([strict["t90"] if strict else 0.0])
    x = optical(raw[None])
    x[:, :, :178] = 0
    return process(raw[None], x, h, g, starts)[0]


if __name__ == "__main__":
    import argparse, json
    from pathlib import Path

    p = argparse.ArgumentParser()
    p.add_argument("archivo", type=Path)
    p.add_argument("--diagnostico", action="store_true")
    args = p.parse_args()
    row = analyze(args.archivo)
    v = row["196"]
    print(
        "Investigación ·",
        "Sin cifra" if not v else "≥8 s" if v["t90"] >= 8 else f"{v['t90']:.2f} s",
    )
    if args.diagnostico:
        print(
            json.dumps(
                {k: v for k, v in row.items() if k not in ("curves", "predictions")},
                allow_nan=False,
                ensure_ascii=False,
            )
        )
