"""Separar el reloj de la evidencia de cruce. Nunca se usa la referencia simulada para decidir."""

from collections import defaultdict

import numpy as np


def describe(a, pair, families):
    # Reducir primero réplicas de representación, después las tres familias.
    ids = defaultdict(list)
    for i, k in enumerate(families):
        ids[k].append(i)
    y = np.array(pair, dtype=float)
    if y.shape != (2, len(families), 9) or not np.isfinite(y).all():
        raise ValueError("Salida de red")
    family = np.stack([np.median(y[:, idx], axis=1) for idx in ids.values()], axis=1)
    z = family[:, :, 0]
    d = family[:, :, 3]
    raw = family[0, :, :]
    # Evitar que sumar variantes de la misma arquitectura cuente como nuevos votos independientes.
    new = float(np.median(raw[:, 1]))
    step = float(np.median(raw[:, 2]))
    spread = float(np.ptp(raw[:, 1]))
    q = float(np.median(y[0, :, 7]))
    robust = float(0.5 * np.median(z[1]) + 0.5 * z[1].min())
    baseline = float(0.5 * np.median(z[0]) + 0.5 * z[0].min())
    t = float(np.median([new, step, a["time"], a["t"], a["legacy"]]))
    clock = 0.42 * new + 0.2 * step + 0.25 * t + 0.13 * a["time"]
    return dict(
        primary=baseline,
        robust=robust,
        margin=float(z.min()),
        minority=float(np.quantile(y[0, :, 0], 0.15)),
        initial=float(d[0].max()),
        alternate=float(d[1].max()),
        low=float(np.median(raw[:, 4])),
        unct=q,
        span=spread,
        offset=abs(new - step),
        shift=abs(float(np.median(family[1, :, 1])) - new),
        new=new,
        step=step,
        clock=clock,
        prior=a["time"],
        change=abs(clock - a["time"]),
        deviation=float(np.median(abs(y[0, :, 1] - new))),
        width=float(np.median(raw[:, 6])),
        upper=float(np.median(raw[:, 3] + raw[:, 5])),
        rate=float(np.median(raw[:, 8])),
        residual=max(a["rbD"], a["greenD"], a["rgbD"]),
        spectral=0.35 * a["rb"] + 0.25 * a["green"] + 0.4 * a["rgb"],
        quality=min(a["visible"], a["count"] / 13.0),
        rgb=a["rgb"],
        rb=a["rb"],
        green=a["green"],
        support=a["support"],
        stable=a["stable"],
        clip=a["clip"],
        delta=a["delta"],
        count=a["count"],
        risk=a["risk"],
        raw=a["raw"],
        dispersion=a["spread"],
        legacy=a["legacy"],
        previous=a["z"],
        drop=a["drop"],
        regions=a["regions"],
        snr=a["snr"],
        first=a["initial"],
    )
