"""Riesgo compartido entre la fecha directa y el reloj cromático."""

import numpy as np
from evidencia108 import aligned, features, initial, update, selection, sigmoid


def signals(a, out):
    u = features(a, out)
    t = u["late"]
    v = u["peak"]
    initial_rgb = a.x[:, 0, 172:175]
    above = initial_rgb.max(1)
    ceiling = abs(initial_rgb - 0.98).min(1)
    noise = out[6].mean(1)
    residual = abs(noise).mean((1, 2))
    changes = abs(np.diff(noise, axis=1)).mean((1, 2))
    loc = aligned(u["deficit"], t)
    disagreement = abs(u["previous"] - t)
    x = np.column_stack(
        [
            t,
            u["risk"],
            u["quality"],
            u["width"],
            u["scatter"],
            u["spread"],
            u["stable"],
            u["tail"],
            u["near"],
            u["prior"],
            u["safe"],
            u["dist"],
            residual,
            changes,
            above,
            ceiling,
            loc,
            disagreement,
            initial_rgb,
        ]
    )
    return u, x


def fit(x, target):
    # Características no lineales con capa oculta fija y dos salidas logísticas.
    mean = x.mean(0)
    scale = x.std(0).clip(0.015)
    z = ((x - mean) / scale).clip(-3, 3)
    w = np.random.default_rng(111263).normal(size=(z.shape[1], 32)) / np.sqrt(
        z.shape[1]
    )
    h = np.column_stack([z, np.tanh(z @ w), np.ones(len(x))])
    penalty = np.diag([38.0] * (h.shape[1] - 1) + [0.01])
    theta = np.zeros((h.shape[1], 2))
    for j in (0, 1):
        b = theta[:, j]
        # Los controles carecen de fecha verdadera y solo supervisan el veto óptico.
        active = ~target[:, 1] if j == 0 else np.ones(len(h), bool)
        design = h[active]
        y = target[active, j]
        for _ in range(10):
            p = sigmoid(design @ b)
            grad = design.T @ (p - y) + penalty @ b
            b -= np.linalg.solve((design.T * (p * (1 - p))) @ design + penalty, grad)
    return dict(
        mean=mean.tolist(), scale=scale.tolist(), w=w.tolist(), theta=theta.tolist()
    )


def predict(x, p):
    z = ((x - p["mean"]) / p["scale"]).clip(-3, 3)
    h = np.column_stack([z, np.tanh(z @ p["w"]), np.ones(len(x))])
    return sigmoid(h @ p["theta"])


def candidate(a, u, risk):
    joint, unsafe = risk.T
    direct, local = u["late"], u["peak"]
    prior = a.v[:, 1]
    date = 0.5 * direct + 0.25 * local + 0.25 * prior
    band = np.digitize(date, [4, 6])
    ok = (
        (u["safe"] > 0)
        & (u["tail"] < 0.115)
        & (u["quality"] > -0.8)
        & (abs(direct - local) < 0.7)
        & (aligned(u["curve"], date, 0.5) > 0.32)
        & (date >= 1)
        & (date < 9.5)
    )
    score = (
        0.60 * u["safe"]
        + 0.40 * u["support"]
        + 0.75 * u["prior"]
        + 0.75 * u["quality"]
        - 1.1 * u["agreement"]
        - 0.5 * u["stable"]
        - 4.0 * joint
        - 6.0 * unsafe
    )
    return date, band, ok, score, joint


def issue(candidate, old, offset, cuts, blend):
    date, b, ok, q, joint = candidate
    admit = (old < 0) & ok & (q > np.array(cuts)[b])
    aim = date - offset
    adjust = (
        (old > 0) & (abs(aim - old) < 1.25) & (aim > 0) & (aim < 9.7) & (date < 9.6)
    )
    alpha = blend * (1 - joint) ** 2
    return np.where(admit, date, np.where(adjust, old + alpha * (aim - old), old))


def learn(a, before, out, t, shifts, split):
    u, x = signals(a, out)
    old, off = initial(before, a)
    controls = (t < 0) | (t + shifts > 9.9)
    both = (abs(t - u["late"]) >= 0.5) & (abs(t - u["peak"]) >= 0.5)
    joint = both & ~controls
    groups = np.unique(split // 1000, return_inverse=True)[1]
    assert len(np.unique(groups)) == 12

    # Estimar ambos riesgos sobre perfiles ajenos al entrenamiento profundo.
    def train(mask):
        return fit(x[mask], np.column_stack([joint, controls])[mask])

    oof = np.zeros((len(t), 2))
    models = []
    for i in range(12):
        test = groups == i
        p = train(~test)
        models.append(p)
        oof[test] = predict(x[test], p)
    ev = candidate(a, u, oof)
    date, b, ok, q, j = ev
    group = controls & ok & (old < 0)
    peak = q[group].max(initial=0.0)
    cuts = [
        float(max(1.0, peak - 1.5, q[group & (b == i)].max(initial=0))) + 1.15
        for i in range(3)
    ]

    def options():
        for blend in (0.0, 0.25, 0.5, 0.75):
            for cut in ([1e6] * 3, cuts):
                yield dict(cuts=cut, blend=blend), issue(ev, old, off, cut, blend)

    p, report = selection(old, t, options())
    p["models"] = models
    report.update(
        initialCuts=cuts,
        eligible=int(ok.sum()),
        eligibleControls=int(group.sum()),
        brier=[
            float(np.mean((oof[~controls, 0] - joint[~controls]) ** 2)),
            float(np.mean((oof[:, 1] - controls) ** 2)),
        ],
    )
    return p, report


def apply(a, before, out, p):
    u, x = signals(a, out)
    risk = np.mean([predict(x, m) for m in p["models"]], 0)
    ev = candidate(a, u, risk)
    old, off = initial(before, a)
    return update(
        a,
        before,
        issue(ev, old, off, p["cuts"], p["blend"]),
        "dos relojes con riesgo compartido",
    )
