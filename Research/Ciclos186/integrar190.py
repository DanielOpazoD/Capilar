"""Combinar candidatos condicionando la fecha al cruce y separando admisión y error."""

import numpy as np
from lectura184 import branches
from reloj178 import summary
from evidencia182 import logistic, apply, logit


def inputs(a, z, err):
    # Solo datos observables de una toma. Anclar el reloj en 178 cuando hay decisión.
    base = a["take"] | branches(a, None)["rescue"]
    p, n, f, o, early, hn, hf, ho, hm = a["support"].T
    sd, sp, u, r, df, ss, gap, sm = a["optical"].T
    q = z.mean(1)
    post = 0.35 * a["posterior"] + 0.15 * a["clean"] + 0.15 * a["gpu"] + 0.35 * q
    center, width, median, peak, mass = summary(post)
    old = a["t178"]
    ref = np.where(base, old, median)
    curves = [a["posterior"], a["gpu"], a["clean"], q, post] + list(
        z.transpose(1, 0, 2)
    )
    risk = [
        logit(n),
        logit(f),
        logit(o),
        logit(p),
        hf,
        hm,
        hn,
        ho,
        ss,
        sd,
        sp,
        df,
        u,
        gap,
        r,
    ]
    time = [
        ref,
        ref**2 / 10,
        ss,
        sd,
        df,
        r,
        hf,
        hn,
        hm,
        sm,
        a["strict"],
        a["prior"],
        old - ref,
        a["when"] - ref,
    ]
    for v in curves:
        mu, s, m, k, h = summary(v)
        risk.extend([logit(1 - v[:, -1]), s, h, np.abs(m - ref)])
        time.extend([np.clip(m - ref, -1, 1), np.clip(mu - m, -0.5, 0.5), s, h])
    risk.extend([*err.T, z[:, :, -1].std(1), a["disagreement"]])
    time.extend(err.T)
    x = np.column_stack(time)
    x = np.column_stack([x, x * np.tanh((ref[:, None] - 5) / 2)])
    # La verificación física excluye un cruce sostenido únicamente por la puntuación neuronal.
    ok = (
        (hf > 0.40)
        & (hm > 0.45)
        & (q[:, -1] < 0.12)
        & (mass > 0.50)
        & (abs(median - a["when"]) < 0.6)
    )
    # Un margen neuronal estricto puede corroborar una toma sin el indicador de persistencia.
    guard = np.maximum(a["gpu"][:, -1], q[:, -1])
    ok &= ((p > 0.6) & (ss > 0)) | ((guard < 0.025) & (mass > 0.6))
    return dict(
        keep=base,
        time=x,
        risk=np.column_stack(risk),
        ref=ref,
        ok=ok,
        posterior=post,
        guard=guard,
    )


def fitdate(d, t, train, reg):
    if reg == 0:
        return dict(reg=0)
    active = train & np.isfinite(t) & (d["keep"] | d["ok"])
    x = d["time"][active]
    mu = x.mean(0)
    sd = x.std(0).clip(0.001)
    x = np.column_stack([np.ones(len(x)), ((x - mu) / sd).clip(-3, 3)])
    y = (t[active] - d["ref"][active]).clip(-0.85, 0.85)
    ridge = np.eye(x.shape[1]) * reg
    ridge[0, 0] = 0
    weights = np.ones(len(y))
    for _ in range(6):
        beta = np.linalg.solve(
            x.T @ (x * weights[:, None]) + ridge, x.T @ (y * weights)
        )
        weights = 0.24 / np.maximum(0.24, abs(y - x @ beta))
    return dict(mean=mu.tolist(), scale=sd.tolist(), beta=beta.tolist(), reg=reg)


def estimate(d, model):
    if not model["reg"]:
        return d["ref"]
    x = ((d["time"] - model["mean"]) / model["scale"]).clip(-3, 3)
    change = np.column_stack([np.ones(len(x)), x]) @ model["beta"]
    return (d["ref"] + change.clip(-0.35, 0.35)).clip(0.5, 9.75)


def trainrisk(d, t, sel, date):
    pos = np.isfinite(t)
    active = sel & pos
    x = d["risk"]
    return [
        logistic(x[sel], pos[sel], 20.0),
        logistic(x[active], (abs(t - date) < 0.5)[active], 50.0),
        logistic(x[active], (abs(t - date) < 1)[active], 50.0),
    ]


def scores(d, models):
    return np.column_stack([apply(d["risk"], m) for m in models])


def choose(d, s, cut):
    return d["ok"] & (s > np.asarray(cut[:3])).all(1) & (d["guard"] < cut[3])


def decision(d, policy):
    date = estimate(d, policy["clock"])
    s = scores(d, policy["risk"])
    return d["keep"] | choose(d, s, policy["cut"]), date, s
