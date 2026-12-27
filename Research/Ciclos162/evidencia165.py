"""Evidencia del cruce sin fechas propuestas ni etiquetas del simulador."""

import numpy as np
from motores133 import calibrate, apply
from desarrollo139 import summary


def signals(past, previous, f, m, old, q, flow):
    return dict(
        past=past,
        previous=previous,
        margin=m,
        persistent=f["persistent"],
        terminal=f["terminal"],
        unc=f["uncertainty"],
        score=f["score"],
        raw=f["raw"],
        signals=old[0],
        support=old[1],
        flow=flow,
        df=q["level"],
        vote=q["vote"],
        sigma=q["sigma"],
    )


def design(d, r):
    # Las ramas con restauración (1 y 3) no entran en la puerta.
    v, h, u, s, z, noise = (
        r[k][:, ::2].astype(float)
        for k in ("vote", "half", "one", "stable", "level", "sigma")
    )
    instant = v[:, :, -3:].min(2)
    sustained = s[:, :, -2:].mean(2)
    half = h[:, :, -2:].mean(2)
    one = u[:, :, -2:].mean(2)
    worst = z[:, :, -3:].max(2)
    err = noise[:, :, -3:].mean(2)
    # Diferencias entre confirmaciones de la MISMA ventana vistas con distinto retraso.
    delay = np.stack([v[:, :, :-4], h[:, :, 2:-2], u[:, :, 4:]], axis=-1)
    revision = np.std(delay, axis=3)
    shifts = np.diff(z, axis=2)
    flow = d["flow"].astype(float)
    risk = np.column_stack(
        [
            flow.mean(1),
            flow.max(1),
            flow[:, -5:].mean(1),
            abs(shifts).max(2),
            abs(shifts[:, :, -6:]).mean(2),
            np.abs(z[:, 0] - z[:, 1]).mean(1),
            revision.mean(2),
            revision[:, :, -4:].mean(2),
        ]
    )
    newer = np.column_stack([instant, sustained, half, one, worst, err, risk])
    score = np.column_stack([d["signals"], d["raw"], newer])
    recent = np.minimum(instant, sustained).min(1)
    lag = (0.65 * half + 0.35 * one).min(1)
    penalty = err.max(1)
    peak = worst.max(1)
    return score, recent, lag, penalty, peak


def evidence(d, x, model):
    score, recent, lag, penalty, peak = x
    joint = apply(score, model)
    support = recent * 0.45 + lag * 0.55 - 36 * penalty
    # Son puntuaciones, no probabilidades clínicas.
    return {
        "late": support,
        "joint": joint,
        "both": joint + 0.75 * support,
        "prior": joint + 0.75 * support + np.clip(d["margin"], -2, 2),
        "clean": support - 26 * d["unc"] - 12 * d["terminal"],
    }


def eligibility(d, x):
    _, recent, lag, penalty, peak = x
    yes = d["persistent"] & (recent > 0) & (lag > 0) & (peak <= 0.10)
    return dict(
        independent=yes, corroborated=yes & d["previous"], strict=yes & d["support"]
    )


def vetoes(d, x):
    _, recent, lag, penalty, peak = x
    # Ante discrepancias se descarta incluso una decisión antigua.
    severe = (lag < 0) & ((recent < 0) | (peak > 0.10))
    return dict(
        conflict=severe,
        doubt=(recent < 0) | (lag < 0) | (peak > 0.10),
    )


def decision(d, r, policy):
    x = design(d, r)
    yes = eligibility(d, x)[policy["eligible"]]
    out = evidence(d, x, policy["model"])[policy["name"]] - policy["cut"]
    veto = vetoes(d, x)[policy["veto"]]
    selected = (d["past"] | (yes & (out > 0))) & ~veto
    assert np.all(~selected | d["persistent"])
    return selected, dict(margin=out, lag=x[2], peak=x[4], veto=veto, eligible=yes)


def train(d, r):
    x = design(d, r)
    y = d["ok"]
    p = d["persistent"]
    past = d["past"]
    group = d["fold"]
    masks = eligibility(d, x)

    def fit(train):
        model = calibrate(x[0], y, train & p)
        candidates = {}
        for kind, mask in masks.items():
            for name, s in evidence(d, x, model).items():
                # Incluir controles sin unanimidad en los límites.
                eligible = (
                    p
                    if kind == "independent"
                    else (p & d["previous"])
                    if kind == "corroborated"
                    else d["support"]
                )
                negative = train & eligible & ~y
                assert negative.any()
                spread = np.std(s[train & eligible & y])
                cut = float(s[negative].max() + 0.12 * spread)
                candidates[(kind, name)] = (mask & (s > cut), cut)
        return model, candidates

    model, full = fit(np.ones_like(y))
    oof = {k: np.zeros_like(y) for k in full}
    for j in np.unique(group):
        _, candidates = fit(group != j)
        for k, (m, _) in candidates.items():
            oof[k] |= m & (group == j)
    report = {}
    for (kind, name), (a, cut) in full.items():
        for veto, v in vetoes(d, x).items():
            sel = (past | a) & ~v
            held = (past | oof[kind, name]) & ~v
            report[kind + "/" + name + "/" + veto] = dict(
                pooled=summary(d, sel),
                held=summary(d, held),
                cut=cut,
                vetoed=int((past & v).sum()),
            )

    def rank(k):
        t = report[k]
        tests = [t["held"], t["pooled"]]
        # Prioridad absoluta a falsos entre grupos apartados.
        return (
            -max(a["all"]["fp"] for a in tests),
            min(a["all"]["valid"] + a["recentSlow"]["valid"] for a in tests),
            k.endswith("conflict"),
        )

    best = max(report, key=rank)
    kind, name, veto = best.split("/")
    policy = dict(
        eligible=kind, name=name, veto=veto, cut=report[best]["cut"], model=model
    )
    return policy, report
