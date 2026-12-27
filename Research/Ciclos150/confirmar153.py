"""Confirmación con una segunda lectura diferencial. Sin tiempos candidatos."""

import numpy as np
from motores133 import calibrate, apply
from invariante148 import review
from desarrollo139 import summary


def contradicted(g):
    return (
        (g["residue"] > 0.1)
        & (g["corroboration"] == 0)
        & (g["confidence"] < 0)
        & (g["low"] < 0)
    )


def uncertain(x, mask):
    risk = np.ones(len(mask))
    conflict = np.zeros(len(mask), bool)
    if mask.any():
        clean = review(x[mask])
        risk[mask] = clean["risk"]
        conflict[mask] = contradicted(clean)
    return risk, conflict


def sensors(n):
    v = n["vote"].astype(float)
    s = n["stable"].astype(float)
    peak = n["level"][:, :, -3:].max(2)
    unc = n["sigma"][:, :, -3:].mean(2)
    conf = 0.5 * (v[:, :, -3:].min(2) + s[:, :, -2:].mean(2))
    return peak, unc, conf


def evidence(n, m, f):
    peak, unc, conf = sensors(n)
    raw, diff = conf[:, :2], conf[:, 2:]
    features = np.column_stack(
        [
            m,
            f["uncertainty"],
            f["terminal"],
            f["score"],
            peak,
            unc,
            conf,
            conf.min(1),
            conf.std(1),
            np.abs(raw - diff).mean(1),
            np.abs(conf[:, ::2] - conf[:, 1::2]).mean(1),
            np.abs(peak[:, :2] - peak[:, 2:]).mean(1),
            np.abs(n["level"][:, :2] - n["level"][:, 2:]).mean((1, 2)),
            peak.max(1),
            unc.max(1),
        ]
    )
    # La lectura extra exige evidencia positiva en ambas versiones del
    # detector diferencial y persistencia óptica multirreferencia de 148.
    support = f["persistent"] & (diff.min(1) > 0) & (peak[:, 2:].mean(1) <= 0.1)
    return features, support


def indicators(n, m, f, risk, model):
    x, s = evidence(n, m, f)
    peak, unc, conf = sensors(n)
    logit = apply(x, model)
    # Penalizaciones por incertidumbre de la lectura sin deriva y por
    # desacuerdo de ramas. No equivalen a probabilidades calibradas.
    q = risk + 0.012 * np.maximum(-m, 0)
    gap = conf.std(1)
    weak = conf[:, 2:].min(1)
    scaled = -100 * q
    return s, dict(
        corrected=scaled,
        differential=weak - 0.5 * gap + scaled,
        joint=logit + scaled,
        learned=logit,
        conservative=logit + 2 * scaled - 0.5 * gap,
    )


def decide(n, m, f, risk, previous, gate, conflict):
    s, score = indicators(n, m, f, risk, gate["model"])
    value = score[gate["name"]] - gate["cut"]
    # Mantener la comprobación fijada en 148-R bajo el mismo requisito
    # diferencial. Si falta el 136, la contradicción neutralizada veta.
    corroborated = 0.031 - risk - 0.012 * np.maximum(-m, 0)
    margin = np.where(s & previous, np.maximum(np.maximum(value, corroborated), m), m)
    margin = np.where(conflict & ~previous, np.minimum(margin, 0), margin)
    return f["persistent"] & (margin > 0), margin


def learn(n, m, f, risk, old):
    x, s = evidence(n, m, f)
    a = (m > 0) & f["persistent"]
    extra = s & ~a & old["previous"]
    y = old["ok"]
    assert not np.any(a & ~y)

    def candidates(train):
        model = calibrate(x, y, train & f["persistent"])
        _, scores = indicators(n, m, f, risk, model)
        return model, scores

    model, scores = candidates(np.ones(len(y), bool))

    # El margen usa dispersión robusta de positivos, independiente de las
    # diferencias de escala entre indicadores.
    def threshold(v, tr):
        lo, hi = np.quantile(v[tr & extra & y], [0.25, 0.75])
        return float(np.max(v[tr & extra & ~y]) + 0.15 * (hi - lo))

    oof = {k: a.copy() for k in scores}
    for g in np.unique(old["fold"]):
        tr = old["fold"] != g
        _, held = candidates(tr)
        for k, v in held.items():
            oof[k] |= (~tr) & extra & (v > threshold(v, tr))
    report = {}
    for k, v in scores.items():
        cut = threshold(v, np.ones(len(y), bool))
        sel = a | (extra & (v > cut))
        report[k] = dict(cut=cut, pooled=summary(old, sel), oof=summary(old, oof[k]))

    def utility(k):
        def gain(z):
            return z["all"]["valid"] + z["recentSlow"]["valid"]

        r = report[k]
        return (-r["oof"]["all"]["fp"], min(gain(r["pooled"]), gain(r["oof"])))

    choice = max(scores, key=utility)
    return dict(name=choice, cut=report[choice]["cut"], model=model), report
