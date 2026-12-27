"""Reconstrucción y comprobación temporal. Sin información externa al video."""

import numpy as np
from reloj141 import integrated, sigmoid, AXIS
from motores133 import apply, calibrate


def group(a, direct):
    # Ramas impares con perturbaciones de códec, pares sin restauración.
    return a[:, 0::2] if direct else a[:, 1::2]


def temporal(r, direct=False):
    # Conservar las dos variantes ópticas incluso al especializar por procedencia.
    y = {k: group(v, direct).astype(float) for k, v in r.items()}
    mass = y["pmf"][:, :, :-1]
    cens = y["pmf"][:, :, -1]
    conditional = mass / mass.sum(2, keepdims=True).clip(1.0e-9)
    centers = np.maximum(0.5, AXIS - 0.125)
    when = (conditional * centers).sum(2)
    sd = np.sqrt((conditional * (centers - when[:, :, None]) ** 2).sum(2))

    def clock(a):
        return np.column_stack([integrated(b) for b in a.transpose(1, 0, 2)])

    # Primera fecha con tres ventanas sucesivas positivas. Únicamente
    # utiliza información hasta la tercera ventana. 10 codifica ausencia.
    yes = np.minimum(y["instant"], (0.10 - y["now"]) * 35) > 0
    run = yes[:, :, :-2] & yes[:, :, 1:-1] & yes[:, :, 2:]
    causal = np.where(run.any(2), AXIS[run.argmax(2)], 10.0)
    instant = clock(sigmoid(y["instant"]))
    state = clock(sigmoid(y["state"]))
    level = clock(sigmoid((0.10 - y["level"]) / 0.014))
    last = y["level"][:, :, -3:].mean(2)
    unc = y["sd"][:, :, -3:].mean(2)
    slope = y["level"][:, :, -5] - y["level"][:, :, -1]
    stability = y["sustain"][:, :, -2:].mean(2)
    posterior = y["state"][:, :, -2:].mean(2)
    change = y["tail"][:, :, -5]
    p = 1 - cens
    tail = np.column_stack(
        [
            p,
            posterior,
            last,
            unc,
            slope,
            stability,
            change,
            abs(change - slope),
            sd,
            abs(y["now"] - y["level"]).mean(2),
            abs(last[:, 0] - last[:, 1]),
            abs(p[:, 0] - p[:, 1]),
        ]
    )
    return dict(
        causal=causal,
        instant=instant,
        level=level,
        state=state,
        when=when,
        sd=sd,
        terminal=last,
        p=p,
        unc=unc,
        descriptors=tail,
    )


def train_domain(r, y, direct, mask):
    x = temporal(r, direct)["descriptors"]
    return calibrate(x, y, mask)


def evidence(r, direct, cal):
    # Las redes comparten una estructura de observación y especializan la
    # calibración en los mismos pares. La salida no es probabilidad clínica.
    x = temporal(r, direct)
    x["domain"] = apply(x["descriptors"], cal)
    return x


def audit_at(t, r, direct):
    # El contraste con 0,10 es sobre el déficit en la fecha propuesta.
    # Un avance a posteriori dentro de la última décima no invalida la fecha.
    ix = (t - 0.5).clip(0, 9.25) * 4
    j = ix.astype(int)
    a = np.arange(len(j))

    def interpolate(name):
        z = group(r[name], direct).mean(1)
        return z[a, j] + (ix - j) * (z[a, np.minimum(j + 1, 37)] - z[a, j])

    past = interpolate("level")
    evolution = interpolate("tail")
    final = group(r["level"], direct)[:, :, -1].mean(1)
    uncertainty = interpolate("sd").clip(0.004)
    return dict(
        residual=past,
        remaining=evolution,
        projected=final + evolution,
        revised=interpolate("state"),
        instant=interpolate("instant"),
        uncertainty=uncertainty,
        excess=(0.5 * (past + evolution + final) - 0.1) / uncertainty,
    )
