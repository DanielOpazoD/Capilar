"""Perfil de una película y estabilidad al deshacer seis campos de luz posibles."""

import numpy as np
from contraluz75 import pulse
from perfiles75 import summarize
from sensibilidad74 import alter

import mapa76
from inferir76 import predict


def reduce(row, aux):
    d = summarize(row)
    a = np.median(row.reshape(11, 3, -1), 0).astype(float)
    v = np.median(a, 0)
    m, c, b, l, e = map(float, aux)
    return dict(
        **d,
        shape=float(0.6 * v[33] + 0.4 * a[:, 33].min()),
        center=v[34],
        edge=v[35],
        dispersion=v[36],
        light=v[37],
        slope=v[38],
        gradient=m,
        floor=0.1 * l,
        tail=0.05 * (c + b),
        maxTail=0.1 * (max(c, b) + np.logaddexp(0, e)),
        split=0.1 * (c - b),
    )


def signatures(models, xs, step=96):
    if not len(xs):
        return []
    device = next(models[0].parameters()).device.type

    def run(data):
        out = []
        for k in range(0, len(data), step):
            x = data[k : k + step]
            batch = x
            if device == "mps" and len(x) != step:
                batch = np.pad(
                    x, ((0, step - len(x)), (0, 0), (0, 0), (0, 0)), mode="edge"
                )
            y = predict(models, batch)[: len(x)]
            out.extend(reduce(j, a) for j, a in zip(y, mapa76.predict(x), strict=True))
        return out

    rows = run(xs)
    # Reservar el análisis contrafactual para señales con evidencia suficiente.
    ids = [
        i
        for i, d in enumerate(rows)
        if min(d["vote"], d["shape"]) > 0.5 and d["upper"] < 0.100
    ]
    if ids:
        z = xs[ids]
        variants = [
            alter(z, b, e, 0.10) for b, e in ((0.9, 3.1), (2.6, 5.8), (5.5, 8.8))
        ]
        variants += [pulse(z, c, w) for c, w in ((2.6, 1.6), (5, 2.4), (8.5, 2.5))]
        for j, p in enumerate(run(np.concatenate(variants))):
            d = rows[ids[j % len(ids)]]
            d.setdefault("tests", []).append(
                {
                    k: p[k]
                    for k in ("t", "vote", "shape", "gradient", "upper", "maxTail")
                }
            )
    for d in rows:
        v = d.get("tests", [])
        d.update(
            tests=v,
            minVote=min([d["vote"]] + [p["vote"] for p in v]),
            minShape=min([d["shape"]] + [p["shape"] for p in v]),
            minMap=min([d["gradient"]] + [p["gradient"] for p in v]),
            maxUpper=max([d["upper"]] + [p["upper"] for p in v]),
            maxTime=max([0.0] + [abs(p["t"] - d["t"]) for p in v]),
        )
    return rows
