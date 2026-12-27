"""Habilitar una lectura tardía solo con respaldo del estado residual por ventana."""

import numpy as np
from rescate96 import indicators, initial, choose, decide


def preference(c, when):
    # Rival trajectories share their early amplitudes. Evaluate relative fit near and after the proposed T90.
    x = np.median(c, axis=1)
    axis = 0.5 + 0.25 * np.arange(38)
    near = np.clip((axis[None] - when[:, None] + 1.5) / 1.5, 0, 1)
    near /= np.maximum(near.sum(1, keepdims=True), 1.0)
    losses = []
    for power in (0.85, 1.2, 1.7, 2.3):
        template = 10 ** (-((axis[None] / when[:, None].clip(1, 10)) ** power))
        coef = (x[:, :8] * template[:, :8, None]).sum(1) / (
            0.02 + (template[:, :8] ** 2).sum(1, keepdims=True)
        )

        def loss(curve):
            z = abs(x - curve[:, :, None] * coef[:, None]).reshape(len(x), 38, 13, 3)
            return (np.median(z.mean(3), axis=2) * near).sum(1)

        losses.append([loss(template), loss(np.maximum(template, 0.112))])
    go, halt = np.min(losses, axis=0)
    return ((halt - go) / (0.012 + halt + go)).clip(-1, 1)


def evidence(a, out):
    u = indicators(a, out)
    probs = 1 / (1 + np.exp(-out[4].clip(-30, 30)))
    # Require support in three consecutive windows. A late single sample is insufficient.
    stages = probs[:, :, :, 2].mean(1)
    support = np.minimum.reduce([stages[:, i : i + 36] for i in range(3)])
    likely = support > 0.52
    onset = 0.5 + 0.25 * likely.argmax(1)
    when = u["dates"][:, 0]
    mismatch = abs(when - onset)
    # A wide 88–92% band is a reason to wait, not evidence for T90.
    band = (probs[:, :, :, -3] - probs[:, :, :, -1]).clip(0, 1)
    width = band[:, :, -4:].mean((1, 2))
    conservative = probs[:, :, -3:, 2].mean(2).min(1)
    q = a.v[:, 14].clip(-3, 3)
    score = u["odds"] + 0.5 * q - u["scatter"] - mismatch - 2 * width + conservative
    contrast = preference(out[2], when)
    scores = np.column_stack(
        [
            score + 2 * contrast,
            score + 0.6 * u["low"] + contrast,
            u["low"] + u["q"] + q + conservative - 1.4 * mismatch - 6 * u["residual"],
        ]
    )
    times = np.column_stack(
        [
            when,
            u["dates"][:, 1],
            0.75 * when + 0.25 * onset,
            0.5 * (u["dates"][:, 2] + onset),
        ]
    )
    ok = (
        (when >= 4.5)
        & (u["ready"] > 0)
        & (u["residual"] < 0.14)
        & (u["tail"] < 0.11)
        & (u["low"] > -0.65)
        & (u["scatter"] < 0.72)
        & (u["agreement"] < 1.0)
        & likely.any(1)
        & (mismatch < 0.85)
    )
    return scores, times, ok


def learn(a, before, out, t, shifts, split):
    return choose(
        evidence(a, out),
        initial(before, a)[0],
        t,
        shifts,
        gaps=(1.0, 0.5, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 100.0),
    )


def apply(a, before, out, p):
    return decide(a, before, evidence(a, out), p)
