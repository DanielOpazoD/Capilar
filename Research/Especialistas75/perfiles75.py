"""Observaciones y pruebas de sensibilidad de una única película, sin etiqueta ni mano."""

import numpy as np
from inferir73 import challenge
from sensibilidad74 import alter

from inferir75 import predict
from prefijo75 import profiles as prefix

GRID = np.arange(38) * 0.25 + 0.50


def summarize(y):
    # Once representaciones por familia. Ni las zonas ni las redes son repeticiones
    # independientes de una mano. El orden es recurrente, dilatada y atención.
    f = np.median(y.reshape(11, 3, -1), 0).astype(float)
    v = np.median(f, 0)
    z = 0.65 * f[:, 0] + 0.35 * f[:, 26]
    risk = v[17:21]
    w = f[:, 13:17].mean(0)
    times = v[9:13]
    t = v[21]
    return dict(
        t=t,
        individual=f[:, 21].tolist(),
        clock=times.tolist(),
        weights=w.tolist(),
        general=v[12],
        error=risk.tolist(),
        fail=float(risk @ w),
        spread=float(np.ptp(f[:, 21])),
        choices=(1 / (1 + np.exp(-v[22:26]))).tolist(),
        selected=int(w.argmax()),
        mad=float(np.median(np.abs(y[:, 21] - t))),
        vote=float(0.6 * np.median(z) + 0.4 * min(z)),
        probability=float(v[29]),
        marginal=float(v[31]),
        slow=float(v[28]),
        remain=v[3],
        upper=v[3] + v[5],
        width=v[6],
        terminal=v[32],
        before=float(v[30]),
        low=v[4],
        joint=float(np.min(z)),
    )


def optical(row, t):
    # Reconstrucción diferencial RGB contra la falange. Eliminar también el
    # componente acromático y comparar con el halo de ocho posiciones.
    x = row.astype(float)
    shaft = x[..., 6:9]
    rel = x[..., :3] - shaft
    chrom = x[..., 18:20]
    ring = x[:, 5:, 3:6] - shaft[:, 5:]

    def project(a):
        init = np.median(a[:3], axis=0)
        # Un punto de baja amplitud no debe determinar la dirección inicial.
        pooled = np.median(init, axis=0, keepdims=True)
        ref = 0.5 * init + 0.5 * pooled
        norm = (ref**2).sum(-1)
        return (a * ref).sum(-1).sum(1) / (norm.sum() + 1e-5)

    core = project(rel[:, :5])
    outside = project(rel[:, 5:])
    optical = project(chrom)
    halo = project(ring)
    slope = np.median(np.diff(optical[-6:])) * 4
    at = np.clip(t + 0.75, 0.5, 9.75)
    return dict(
        initial=float(np.linalg.norm(np.median(rel[:3].mean(1), axis=0))),
        core=float(np.median(core[-5:])),
        outside=float(np.median(outside[-5:])),
        chrom=float(np.median(optical[-5:])),
        halo=float(np.median(halo[-5:])),
        slope=float(slope),
        at=float(np.interp(at, GRID, optical)),
        drift=float(np.median(abs(core - outside))),
        alignment=float(np.median(abs(0.5 * (core + outside) - optical))),
    )


def plausible(d):
    # Descartar cálculos costosos solo si el voto original ya impide un rescate.
    return d["vote"] >= 0.8 and d["upper"] <= 0.095 and d["spread"] <= 1.20


def signatures(models, xs, step=96):
    if len(xs) == 0:
        return []
    device = next(models[0].parameters()).device.type

    def batch(x):
        if device == "mps" and len(x) < step:
            x = np.pad(x, ((0, step - len(x)), (0, 0), (0, 0), (0, 0)), mode="edge")
        return predict(models, x)

    def run(x):
        return np.concatenate([batch(x[i : i + step]) for i in range(0, len(x), step)])[
            : len(x)
        ]

    profiles = []
    for a, y in zip(xs, run(xs), strict=True):
        d = summarize(y)
        profiles.append(dict(**d, optics=optical(a, d["t"]), trials=[]))
    keep = np.flatnonzero([plausible(d) for d in profiles])
    if len(keep):
        a = xs[keep]
        # Deshacer parte del cambio en tres intervalos. Los únicos datos
        # son el color inicial y las posiciones observadas en esta película.
        more = np.concatenate((alter(a, 0.75, 3.0), alter(a, 2.0, 5.5), challenge(a)))
        for j, p in enumerate(run(more)):
            q = summarize(p)
            profiles[keep[j % len(keep)]]["trials"].append(
                {
                    k: q[k]
                    for k in (
                        "t",
                        "vote",
                        "upper",
                        "spread",
                        "fail",
                        "probability",
                        "terminal",
                    )
                }
            )
    for d, kinetic in zip(profiles, prefix(xs), strict=True):
        d["kinetic"] = kinetic
    return profiles
