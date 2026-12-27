"""Una sola toma, sin desenlace simulado ni comparación entre videos."""

import numpy as np
from rutas204 import ROOT, read
from datos186 import transform
from lector202 import emit as previous
from inferir189 import infer as prior_infer
from inferir195 import infer as old_infer
from inferir207 import infer
from rasgos205 import describe
from incertidumbre204 import curve, interval
from fusion208 import inputs, predict


def emit(a, x, geometry, starts):
    rows = previous(a, x, geometry, starts)
    z, err = prior_infer(x)
    net = np.stack([r["predictions"] for r in rows])
    hz = np.stack([r["hazard"] for r in rows])
    new = infer(x)
    spatial = describe(x)
    d = inputs(a, z, err, old_infer(x), net, hz, new, spatial)
    policy = read(ROOT / "Politica.json")
    take, t, s = predict(d, policy)
    bands = interval(new, policy["optical"])
    mid = curve(new)[0]
    for i, r in enumerate(rows):
        assert bool(r["202"]) == bool(geometry[i] and d["accepted"][i])
        r["208"] = (
            dict(t90=float(t[i]), at=float(starts[i]) + 9.9, onset=float(starts[i]))
            if geometry[i] and take[i]
            else None
        )
        r["route208"] = (
            "geometría"
            if not geometry[i]
            else "veto"
            if r["202"] and not r["208"]
            else "abstención"
            if not r["208"]
            else "compartida"
            if r["202"]
            else "nueva"
        )
        r.update(
            score208=s[i].tolist(),
            forecast=new[i, :, :42].tolist(),
            band=bands[i].tolist(),
            optical=mid[i].tolist(),
            orth=float(spatial[i, 0]),
            jack=float(spatial[i, 2]),
            proposal208=float(t[i]),
        )
        for col in ("predictions", "hazard"):
            r.pop(col)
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
    from sello208 import verify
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
            ["178", "mediana", "180", "181", "182", "184", "190", "196", "202", "208"]
        ) | dict(route208=reason)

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
    v = row["208"]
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
