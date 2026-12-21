"""Actualizar la distribución, elegir la ventana y estimar el valor de esperar con casos distintos."""

import numpy as np
from datos174 import AXIS, CENTER


def normalize(x):
    x = np.maximum(x, 1e-10)
    return x / x.sum(-1, keepdims=True)


def calibrate(n, f, y):
    # No multiplicar probabilidades correlacionadas como testigos independientes.
    results = []
    observed = np.eye(39)[y].cumsum(-1)[:, :38]
    for alpha in [0, 0.05, 0.15, 0.30, 0.50, 0.75, 1.0]:
        blend = (1 - alpha) * n + alpha * f
        for power in [0.70, 0.85, 1.0, 1.15, 1.3]:
            q = normalize(blend**power)
            nll = -np.log(q[np.arange(len(q)), :, y]).mean(0)
            brier = np.mean(
                (q.cumsum(-1)[:, :, :38] - observed[:, None, :]) ** 2, (0, 2)
            )
            results.append((float(np.mean(nll + 4 * brier)), alpha, power))
    loss, alpha, power = min(results)
    return dict(alpha=alpha, power=power, objective=loss, comparison=results)


def combine(d, cal):
    a = cal["alpha"]
    return normalize(((1 - a) * d["n"] + a * d["f"]) ** cal["power"])


def clock(y):
    return normalize(np.bincount(y, minlength=39) + 0.5)


def quality(x):
    # Indicadores de disponibilidad, sin color ni fecha de referencia.
    q = x[:, :, [184, 191] + list(range(195, 244, 4))]
    h = np.stack(
        [
            q[:, :, 0],
            q[:, :, 1],
            q[:, :, 2:7].mean(-1),
            q[:, :, 7:].mean(-1),
            q[:, :, 2:].std(-1),
        ],
        2,
    )
    run = h.cumsum(1) / np.arange(1, 39)[None, :, None]
    return np.concatenate([h, run, np.ones_like(h[:, :, :1])], 2)


def quality_fit(x, y, base):
    # Multinomial sobre calidad de registro, con el mismo prior para cada observador.
    z = quality(x).transpose(1, 0, 2)
    coef = np.zeros((38, z.shape[2], 39))
    targets = np.eye(39)[y]
    step = 1.8 / (3 + np.linalg.eigvalsh(z.transpose(0, 2, 1) @ z).max())
    for i in range(120):
        pred = normalize(np.exp(z @ coef) * base)
        grad = z.transpose(0, 2, 1) @ (pred - targets)
        coef -= step * (grad + 1.5 * coef)
    return coef


def quality_predict(x, coef, base):
    return normalize(np.exp(np.einsum("ntd,tdj->ntj", quality(x), coef)) * base)


def action(p):
    # Decisiones sombra. Solo intervalos ya observados; los restantes son pronóstico.
    c = np.cumsum(p[:, :, :38], axis=2)
    past = np.arange(38)[None, :]
    grid = np.arange(38)[:, None]
    mass = np.where(past <= grid, p[:, :, :38], 0)

    def best(width):
        band = np.lib.stride_tricks.sliding_window_view(mass, width, axis=2).sum(-1)
        band = np.where(np.arange(width - 1, 38) <= grid, band, -1.0)
        idx = band.argmax(-1)
        return np.maximum(0, band.max(-1)), CENTER[idx] + (width - 1) * 0.125

    hit, t = best(4)
    within = (abs(CENTER - t[:, :, None]) < 1) * mass
    crossed = c.diagonal(axis1=1, axis2=2)
    large = np.maximum(0, crossed - within.sum(-1))
    # +1 acierto, -1 error mediano, -4 grande, -20 anuncio no confirmado.
    point = 2 * hit - crossed - 3 * large - 20 * (1 - crossed)
    inside, ti = best(8)
    interval = 0.4 * inside - (crossed - inside) - 20 * (1 - crossed)
    interval[:, :7] = -100
    point[:, :3] = -100
    values = np.stack([np.zeros_like(hit), point, interval], -1)
    a = values.argmax(-1)
    return dict(
        action=a,
        value=values.max(-1),
        when=np.where(a == 2, ti, t),
        mass=hit,
        past=crossed,
        point=point,
    )


def realized(act, t, physical):
    # t es la duración. El cruce físico en el eje del lector incluye el error de inicio.
    e = abs(act["when"] - t[:, None])
    good = np.where(
        act["action"] == 2,
        np.where(e <= 1, 0.4, -1),
        np.where(e < 0.5, 1, np.where(e < 1, -1, -4)),
    )
    eligible = physical[:, None] <= AXIS + 0.125
    return np.where(act["action"] == 0, 0, np.where(eligible, good, -20))


def bins(act):
    c = np.digitize(act["past"], [0.1, 0.3, 0.5, 0.7, 0.85, 0.95, 0.98, 0.995])
    h = np.digitize(act["mass"], [0.3, 0.55, 0.75, 0.9])
    return (np.arange(38) // 6 * 9 + c) * 5 + h


def fit_wait(act, t, physical):
    # En vez de confiar en la entropía del propio lector, usar ganancias realizadas en otras manos.
    utility = realized(act, t, physical)
    delta = utility[:, 2:] - utility[:, :-2]
    r = bins(act)[:, :-2].flatten()
    count = np.bincount(r, minlength=315)
    value = np.bincount(r, weights=delta.ravel(), minlength=315) / (count + 24)
    return dict(count=count.tolist(), gains=value.tolist(), cost=0.01)


def wait(act, policy):
    delta = np.asarray(policy["gains"])[bins(act)[:, :-2]]
    return delta, delta > policy["cost"]


def audit_wait(act, t, physical, policy):
    gain, recommend = wait(act, policy)
    u = realized(act, t, physical)
    realized_gain = u[:, 2:] - u[:, :-2]
    out = {}
    for name, z in [("esperar", recommend), ("conservar", ~recommend)]:
        out[name] = dict(
            n=int(z.sum()),
            expected=float(gain[z].mean()) if z.any() else None,
            actual=float(realized_gain[z].mean()) if z.any() else None,
        )
    out["net"] = float(np.mean(recommend * (realized_gain - policy["cost"])))
    out["shadow"] = {}
    for j in [6, 14, 22, 30, 37]:
        a = act["action"][:, j]
        out["shadow"][str(AXIS[j])] = dict(
            point=int((a == 1).sum()),
            interval=int((a == 2).sum()),
            premature=int((u[:, j] == -20).sum()),
            control=int(((a > 0) & ~np.isfinite(t)).sum()),
            mean=float(u[:, j].mean()),
        )
    return out
