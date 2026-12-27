"""Combinar distribuciones por video y limitar la corrección de la fecha."""

import numpy as np
from bases import ROOT, read
from reloj178 import summary
from integrar190 import inputs as historical, decision
from evidencia182 import logistic, apply, logit


def inputs(a, z, err, old, net, hazard):
    prior = historical(a, z, err)
    accepted, t190, base_scores = decision(
        prior, read(ROOT.parent / "Ciclos186/Politica.json")
    )
    old = old.mean(1)
    new = net.mean(1)
    q = new[:, :39]
    h = old[:, :39]
    blend = 0.4 * prior["posterior"] + 0.3 * h + 0.3 * q
    _, width, median, peak, mass = summary(blend)
    anchor = np.where(accepted, t190, median)
    p, n, f, o, early, hn, hf, ho, hm = a["support"].T
    sd, sp, u, r, df, ss, gap, sm = a["optical"].T
    raw = [
        anchor,
        anchor**2 / 10,
        hm,
        hn,
        hf,
        sd,
        r,
        ss,
        a["prior"],
        a["strict"],
        a["t178"] - anchor,
    ]
    risks = [
        *base_scores.T,
        logit(p),
        logit(n),
        logit(f),
        logit(o),
        logit(early),
        sd,
        ss,
        sp,
        r,
        df,
        gap,
        sm,
        hf,
        hm,
        hn,
        ho,
    ]
    dates = []
    for dist in (
        prior["posterior"],
        a["gpu"],
        a["clean"],
        z.mean(1),
        q,
        h,
        hazard,
        blend,
    ):
        mu, s, med, mode, prob = summary(dist)
        delta = med - anchor
        dates.append(med)
        raw.extend([delta.clip(-1, 1), s, prob, (mu - med).clip(-1, 1)])
        risks.extend([logit(1 - dist[:, -1]), s, prob, abs(delta)])
    # El riesgo sin índice actúa como una observación, sin asumir independencia.
    spread = np.std(np.stack(dates[:-2]), 0)
    arm = np.column_stack([summary(dist[:, :39])[2] for dist in net.transpose(1, 0, 2)])
    late = hazard[:, -9:-1].sum(1)
    scale, center, rem, enddev, end, tail = a["signal"].T[:6]
    proxy = np.abs(end) / (np.abs(center) + 0.05)
    noise = tail / (np.abs(center) + 0.05)
    signals = [
        *old[:, 39:].T,
        *new[:, 39:].T,
        *net[:, :, 39:].std(1).T,
        spread,
        arm.std(1),
        late,
        scale,
        center,
        rem,
        enddev,
        end,
        tail,
        noise,
        proxy,
    ]
    raw.extend(signals)
    raw.extend((arm - anchor[:, None]).clip(-1, 1).T)
    risks.extend(signals)
    risks.extend(
        [
            *net[:, :, 39].T,
            net[:, :, 38].max(1),
            net[:, :, 38].std(1),
            a["disagreement"],
        ]
    )
    # Posición del reloj dentro de la distribución, para detectar fechas prematuras.
    axis = 0.375 + 0.25 * np.arange(38)
    for dist in [q, h, blend, hazard]:
        cdf = (dist[:, :38] * np.clip(0.5 + (anchor[:, None] - axis) / 0.25, 0, 1)).sum(
            1
        )
        raw.append(cdf)
        risks.append(cdf)
    raw = np.column_stack(raw)
    raw = np.column_stack([raw, raw * np.tanh((anchor[:, None] - 5) / 2)])
    quality = 1 / (1 + (spread / 0.62) ** 2 + (arm.std(1) / 0.68) ** 2)
    # Corroboración de estimadores físicos y de más de una generación neuronal.
    guard = np.maximum.reduce([q[:, -1], h[:, -1], z.mean(1)[:, -1]])
    eligible = (
        (mass > 0.46)
        & (abs(median - a["when"]) < 0.78)
        & (hf > 0.33)
        & (hm > 0.36)
        & (p > 0.47)
        & (spread < 0.58)
        & (guard < 0.12)
    )
    return dict(
        anchor=anchor,
        quality=quality,
        raw=raw,
        risk=np.column_stack(risks),
        eligible=eligible,
        guard=guard,
        accepted=accepted,
        median=median,
        spread=spread,
        trust=np.minimum(old[:, 39], new[:, 39]),
        dates=np.stack(dates, 1),
    )


def clockfit(d, t, sel, reg):
    if reg == 0:
        return dict(reg=0)
    i = sel & np.isfinite(t) & (d["accepted"] | d["eligible"])
    raw = d["raw"][i]
    mu = raw.mean(0)
    sd = raw.std(0).clip(0.005)
    x = (
        np.column_stack([np.ones(len(raw)), ((raw - mu) / sd).clip(-3, 3)])
        * d["quality"][i, None]
    )
    y = (t[i] - d["anchor"][i]).clip(-1, 1)
    w = np.ones(len(y))
    ridge = reg * np.eye(x.shape[1])
    ridge[0, 0] = 0
    for _ in range(6):
        beta = np.linalg.solve(x.T @ (x * w[:, None]) + ridge, x.T @ (y * w))
        w = 0.25 / np.maximum(0.25, abs(y - x @ beta))
    return dict(reg=reg, mu=mu.tolist(), sd=sd.tolist(), beta=beta.tolist())


def clock(d, model):
    if not model["reg"]:
        return d["anchor"]
    x = ((d["raw"] - model["mu"]) / model["sd"]).clip(-3, 3)
    shift = np.column_stack([np.ones(len(x)), x]) @ model["beta"]
    return (d["anchor"] + d["quality"] * shift.clip(-0.32, 0.32)).clip(0.5, 9.75)


def riskfit(d, t, sel, date):
    x = d["risk"]
    ix = sel & np.isfinite(t)
    return [
        logistic(x[sel], np.isfinite(t[sel]), 20),
        logistic(x[ix], abs(date[ix] - t[ix]) < 0.5, 50),
        logistic(x[ix], abs(date[ix] - t[ix]) < 1, 60),
    ]


def risk(d, policy):
    return np.column_stack([apply(d["risk"], m) for m in policy])


def candidate(d, s, rule):
    return (
        d["eligible"]
        & (s[:, 1] > rule["hit"])
        & (s[:, 2] > rule["safe"])
        & (d["guard"] < rule["guard"])
        & (d["trust"] > rule["trust"])
    )


def approve(d, s, rule):
    preserve = d["accepted"] & (s[:, 2] > rule["veto"])
    return preserve | (candidate(d, s, rule) & (s[:, 0] > rule["cross"]))


def predict(d, policy):
    s = risk(d, policy["risk"])
    return approve(d, s, policy["rule"]), clock(d, policy["clock"]), s
