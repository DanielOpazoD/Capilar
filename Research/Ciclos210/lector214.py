"""Lectura retrospectiva de una película y comparación de sus cuatro relojes."""

import numpy as np
from rutas210 import ROOT, read
from lector202 import emit as previous
from inferir189 import infer as prior
from inferir195 import infer as older
from inferir207 import infer as last
from inferir213 import infer as new
from secuencia211 import predict as sequence
from fusion214 import inputs, predict
from datos186 import transform
from rasgos205 import describe
from incertidumbre204 import curve


def emit(a, x, geometry, starts):
    rows = previous(a, x, geometry, starts)
    z, err = prior(x)
    net = np.stack([r.pop("predictions") for r in rows])
    hz = np.stack([r.pop("hazard") for r in rows])
    n213 = new(x)
    d = inputs(a, z, err, older(x), net, hz, last(x), describe(x), n213, sequence(x))
    policy = read(ROOT / "Politica.json")
    take, date, s, w = predict(d, policy)
    mid = curve(n213)[0]
    for i, r in enumerate(rows):
        assert bool(r["202"]) == bool(geometry[i] and d["b202"][i])
        for k, ok, t in [
            ("208", d["b208"][i], d["dates"][i, 1]),
            ("214", take[i], date[i]),
        ]:
            r[k] = (
                dict(t90=float(t), at=float(starts[i]) + 9.9, onset=float(starts[i]))
                if geometry[i] and ok
                else None
            )
        r["route214"] = (
            "geometría"
            if not geometry[i]
            else "veto"
            if r["202"] and not r["214"]
            else "abstención"
            if not r["214"]
            else "compartida"
            if r["202"]
            else "nueva"
        )
        r.update(
            score214=s[i].tolist(),
            proposal214=float(date[i]),
            weights=w[i].tolist(),
            dates=d["dates"][i].tolist(),
            forecast=n213[i, :, :42].tolist(),
            optical=mid[i].tolist(),
            fast=float(d["fast"][i]),
            slow=float(d["slow"][i]),
        )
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
    from sello214 import verify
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
            [
                "178",
                "mediana",
                "180",
                "181",
                "182",
                "184",
                "190",
                "196",
                "202",
                "208",
                "214",
            ]
        ) | dict(route214=reason)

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
    v = row["214"]
    print(
        "Investigación ·",
        "Sin cifra" if not v else "≥8 s" if v["t90"] >= 8 else f"{v['t90']:.2f} s",
    )
    if args.diagnostico:
        print(
            json.dumps(
                {k: v for k, v in row.items() if k not in ("hazard", "predictions")},
                allow_nan=False,
                ensure_ascii=False,
            )
        )
