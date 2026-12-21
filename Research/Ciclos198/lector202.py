"""Lector retrospectivo y vía experimental en prefijos, sin datos del simulador."""

import numpy as np
from bases import ROOT, read
from datos186 import transform
from inferir189 import infer as prior_infer
from lector196 import emit as previous
from inferir201 import infer
from hazard200 import infer_hazard
from fusion202 import inputs, predict


def prefixes(raw, starts):
    from atlas181 import detail
    from reloj178 import summary

    hz = infer_hazard(transform(detail(raw)))
    bound = read(ROOT / "Causal.json")["limit"]
    records = []
    for z, start in zip(hz, starts, strict=True):
        # Tiempo reconstruido usando solo la masa hasta el primer anuncio.
        # El primer cierre físico es a 0,625 s. El filtro de seguimiento es de archivo completo.
        survive = 1 - np.cumsum(z[:38].astype(float))
        j = np.flatnonzero(survive < bound)
        event = None
        if len(j):
            end = int(j[0])
            truncated = z.copy()
            truncated[end + 1 : 38] = 0
            event = dict(
                t90=float(summary(truncated[None])[2][0]),
                at=float(start + 0.625 + 0.25 * end),
                onset=float(start),
            )
        records.append(
            dict(prefijo=event, hzPrefix=z.tolist(), startPrefix=float(start))
        )
    return records


def emit(a, x, geometry, starts):
    rows = previous(a, x, geometry, starts)
    z, err = prior_infer(x)
    pred = infer(x)
    old = np.stack([r["predictions"] for r in rows]).astype("f")
    hz = infer_hazard(x)
    d = inputs(a, z, err, old, pred, hz)
    take, t, scores = predict(d, read(ROOT / "Politica.json"))
    for i, r in enumerate(rows):
        assert bool(r["190"]) == bool(geometry[i] and d["accepted"][i])
        r["202"] = (
            dict(t90=float(t[i]), at=float(starts[i]) + 9.9, onset=float(starts[i]))
            if geometry[i] and take[i]
            else None
        )
        r["route202"] = (
            "geometría"
            if not geometry[i]
            else "veto"
            if r["190"] and not r["202"]
            else "abstención"
            if not r["202"]
            else "compartida"
            if r["190"]
            else "nueva"
        )
        r["score202"] = scores[i].tolist()
        r["anchor202"] = float(d["anchor"][i])
        r["proposed"] = float(t[i])
        r["predictions"] = pred[i].tolist()
        r["hazard"] = hz[i].tolist()
        for k in (
            "physical",
            "family",
            "curves",
            "risks",
            "mass189",
            "risk190",
            "rawDate",
            "quality",
        ):
            r.pop(k, None)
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
    from sello202 import verify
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
            ["178", "mediana", "180", "181", "182", "184", "190", "196", "202"]
        ) | dict(route202=reason)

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
    v = row["202"]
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
