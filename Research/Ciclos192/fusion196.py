"""Corrección condicionada por incertidumbre con veto de información insuficiente."""

import numpy as np
from datos192 import H, read
from reloj178 import summary
from reloj180 import predict
from evidencia182 import logistic, apply, logit
from integrar190 import inputs as prior_inputs, decision as prior_decision


def inputs(a, z, err, phy, pred, mode="full"):
    prev = prior_inputs(a, z, err)
    take190, t190, score190 = prior_decision(prev, read(H / "Politica.json"))
    t182 = predict(a, read(H.parent / "Ciclos180/Politica.json")["clock181"])[0]
    p, n, f, o, early, hn, hf, ho, hm = a["support"].T
    sd, sp, u, r, df, ss, gap, sm = a["optical"].T
    arm = pred[:, :, :39]
    new = arm.mean(1)
    posterior = 0.65 * prev["posterior"] + 0.35 * new
    mean, width, mid, peak, mass = summary(posterior)
    keep = prev["keep"]
    base = np.where(keep, t182, mid)
    # Usar fechas de cada generación y su discrepancia, sin tratar votos como independientes.
    raw = [
        base,
        (base - 5) ** 2 / 10,
        hm,
        hf,
        hn,
        sd,
        ss,
        r,
        a["strict"],
        a["prior"],
        t190 - base,
        a["t178"] - base,
    ]
    risk = [logit(v) for v in (p, n, f, o, early)] + [
        sd,
        ss,
        sm,
        sp,
        u,
        df,
        gap,
        hf,
        ho,
        hn,
        hm,
        r,
        *score190.T,
    ]
    clocks = [new, posterior, a["posterior"], a["gpu"], z.mean(1), a["clean"]]
    vdates = []
    for data in clocks:
        mu, s, med, point, h = summary(data)
        raw.extend([med - base, mu - med, s, h])
        risk.extend([logit(1 - data[:, -1]), s, h, abs(med - base)])
        vdates.append(med)
    disagreement = np.std(np.array(vdates), axis=0)
    conf = pred[:, :, 39:].mean(1)
    spread = pred[:, :, 39:].std(1)
    newdates = np.array([summary(v)[2] for v in arm.transpose(1, 0, 2)]).T
    armdev = newdates.std(1)
    raw.extend([disagreement, armdev, *np.clip(newdates - base[:, None], -1, 1).T])
    risk.extend([disagreement, armdev, arm[:, :, -1].std(1)])
    if mode != "noTrust":
        raw.extend([*conf.T, *spread.T])
        risk.extend([*conf.T, *spread.T, *pred[:, :, 39].T])
    if mode != "noShape":
        (
            best,
            weighted,
            between,
            span,
            gain,
            loss,
            ampl,
            off,
            end,
            slope,
            noise,
            tail,
            frac,
            variation,
        ) = phy.T
        delta = (weighted - base).clip(-1, 1)
        raw.extend(
            [
                delta,
                (best - base).clip(-1, 1),
                between,
                span,
                ampl,
                off,
                end,
                slope,
                noise,
                tail,
            ]
        )
        risk.extend([abs(delta), *phy[:, 2:].T])
        mismatch = np.minimum(1, abs(delta)) + 0.25 * between + 0.12 * span
    else:
        mismatch = np.zeros_like(base)
    # Una fecha dudosa puede admitirse como mucho con una corrección pequeña.
    quality = 1 / (
        1 + (disagreement / 0.55) ** 2 + (armdev / 0.7) ** 2 + (mismatch / 1.4) ** 2
    )
    quality = quality.clip(0.08, 1)
    raw = np.column_stack(raw)
    raw = np.column_stack([raw, raw * np.tanh((base[:, None] - 5) / 2)])
    ok = (
        (hf > 0.38)
        & (hm > 0.45)
        & (p > 0.55)
        & (mass > 0.5)
        & (abs(mid - a["when"]) < 0.6)
        & (new[:, -1] < 0.09)
    )
    guard = np.maximum(new[:, -1], prev["guard"])
    return dict(
        base=base,
        quality=quality,
        raw=raw,
        risk=np.column_stack(risk),
        ok=ok,
        keep=keep,
        original=a["take"],
        prior=take190,
        old=t190,
        guard=guard,
        posterior=posterior,
        conf=conf,
    )


def fit_clock(d, t, train, reg):
    if reg == 0:
        return dict(reg=0)
    ix = train & np.isfinite(t) & (d["keep"] | d["ok"])
    raw = d["raw"][ix]
    mu = raw.mean(0)
    sigma = raw.std(0).clip(0.001)
    x = (
        np.column_stack([np.ones(len(raw)), ((raw - mu) / sigma).clip(-3, 3)])
        * d["quality"][ix, None]
    )
    y = (t[ix] - d["base"][ix]).clip(-0.85, 0.85)
    ridge = reg * np.eye(x.shape[1])
    ridge[0, 0] = 0
    w = np.ones(len(y))
    for _ in range(5):
        beta = np.linalg.solve(x.T @ (x * w[:, None]) + ridge, x.T @ (w * y))
        w = 0.19 / np.maximum(0.19, abs(y - x @ beta))
    return dict(reg=reg, mu=mu.tolist(), sigma=sigma.tolist(), beta=beta.tolist())


def time(d, clock):
    if not clock["reg"]:
        return d["base"]
    x = ((d["raw"] - clock["mu"]) / clock["sigma"]).clip(-3, 3)
    shift = np.column_stack([np.ones(len(x)), x]) @ clock["beta"]
    return (d["base"] + d["quality"] * shift.clip(-0.28, 0.28)).clip(0.5, 9.75)


def riskfit(d, t, train, date):
    x = d["risk"]
    pos = np.isfinite(t)
    ix = pos & train
    y = abs(t - date)
    return [
        logistic(x[train], pos[train], 18.0),
        logistic(x[ix], y[ix] < 0.5, 42.0),
        logistic(x[ix], y[ix] < 1, 60.0),
    ]


def risks(d, model):
    return np.column_stack([apply(d["risk"], m) for m in model])


def accept(d, s, cut):
    # Puede abstenerse en admisiones antiguas con alto riesgo de error grave.
    cross, acc, large, guard, veto = cut
    safe = s[:, 2] > veto
    new = (
        d["ok"]
        & (s[:, 0] > cross)
        & (s[:, 1] > acc)
        & (s[:, 2] > large)
        & (d["guard"] < guard)
    )
    # El lector 190 también se considera, condicionado al riesgo de fecha.
    supported = d["prior"] & (s[:, 1] > 0.0) & (s[:, 0] > 2.0)
    return ((d["keep"] | supported) & safe) | new


def decide(d, policy):
    s = risks(d, policy["risk"])
    return accept(d, s, policy["cut"]), time(d, policy["clock"]), s
