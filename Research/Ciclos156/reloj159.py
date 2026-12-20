"""Comparar relojes en el mismo tejido, después de confirmar la recuperación."""

import numpy as np
from motores133 import fit, apply
from reloj141 import integrated, subset, sigmoid
from reloj153 import features, times
from desarrollo139 import summary


def motion(x):
    # Diferencias espacio-temporales que cancelan el cambio común del tejido.
    cells = x[:, :, 192:].reshape(len(x), 38, 13, 4).astype(float)
    y = cells[:, :, :, :3]
    dv = np.diff(y, axis=1, prepend=y[:, :1])
    local = np.abs(dv - np.median(dv, 2, keepdims=True)).mean((2, 3))
    support = cells[:, :, :, 3].mean(2)
    light = x[:, :, 178:181].astype(float) - x[:, :, 185:188]
    flicker = abs(np.diff(light, axis=1, prepend=light[:, :1])).mean(2)
    spatial = np.std(y, axis=2).mean(2)
    return np.stack([local, support, flicker, spatial], 2)


def signals(c, args, q, flow):
    v = sigmoid(q["vote"])
    phase = np.column_stack([integrated(v[:, j]) for j in range(4)])
    area = np.column_stack(
        [integrated(sigmoid((0.10 - q["level"][:, j]) / 0.018)) for j in range(4)]
    )
    prior = args[0]
    ticks = np.column_stack([phase, area, args[-1], prior, args[2]])
    gap = (ticks - c[:, None]).clip(-1.5, 1.5)
    focus = np.exp(-0.5 * ((0.5 + np.arange(38) * 0.25 - c[:, None]) / 0.70) ** 2)
    focus /= focus.sum(1, keepdims=True)
    near = (focus[:, :, None] * flow).sum(1)
    rate = np.gradient(q["level"], 0.25, axis=2)
    phaseUnc = (q["sigma"] * focus[:, None]).sum(2)
    temporal = np.column_stack(
        [
            gap,
            abs(gap),
            phase.std(1),
            phaseUnc,
            (rate * focus[:, None]).sum(2),
            (phase[:, 1::2] - phase[:, ::2]),
            np.tanh((c - 5) * 0.8),
        ]
    )
    interactions = np.column_stack(
        [
            near,
            flow.mean(1),
            flow.max(1),
            (gap[:, :, None] * near[:, None, :]).reshape(len(c), -1),
        ]
    )
    extended = np.column_stack([temporal, interactions])
    return temporal, extended, phase


def variants(c, design, models):
    basic, full, phase = design
    result = dict(
        frozen=c, plain=phase[:, ::2].mean(1), restored=phase[:, 1::2].mean(1)
    )
    for k, x in [("timing", basic), ("motion", full)]:
        correction = np.mean([apply(x, m[k]) for m in models], axis=0).clip(-0.4, 0.4)
        for gain in (0.45, 0.8, 1.0):
            result[f"{k}/{gain}"] = (c + gain * correction).clip(0.5, 9.75)
    return result


def train(d, h, z, o, n, q, flow, sel, policy):
    ix = np.flatnonzero(sel & d["ok"])
    args = features(*[subset(v, ix) for v in (d, h, z, o, n)])
    t = d["t"][ix]
    fold = d["fold"][ix]
    c = np.empty(len(ix))
    # Usar sólo la réplica del reloj previo que excluyó a esa mano.
    assert len(policy["models"]) == 6
    for j, model in enumerate(policy["models"]):
        mask = fold == j
        c[mask] = times([x[mask] for x in args], [model])[policy["name"]]
    design = signals(c, args, subset(q, ix), flow[ix])
    target = (t - c).clip(-0.75, 0.75)
    w = 1 + 1.6 * np.exp(-0.5 * ((t - 7) / 1.35) ** 2)
    by = {}
    models = []
    for j in np.unique(fold):
        tr = fold != j
        model = dict(
            timing=fit(design[0][tr], target[tr], w[tr], 420.0),
            motion=fit(design[1][tr], target[tr], w[tr], 660.0),
        )
        models.append(model)
        for name, values in variants(c[~tr], [v[~tr] for v in design], [model]).items():
            by.setdefault(name, np.zeros(len(sel)))[ix[~tr]] = values
    table = {k: summary(d, sel, v) for k, v in by.items()}

    def utility(k):
        def value(a):
            return a["hit"] - a["valid"] * a["mae"] - 2 * a["large"]

        return sum(value(table[k][j]) for j in ["all", "slow", "recentSlow"])

    chosen = max([k for k in table if "/" in k or k == "frozen"], key=utility)
    return dict(name=chosen, models=models), table


def finish(sel, starts, d, h, z, o, n, q, flow, previous, policy):
    events, clocks = [None] * len(sel), [None] * len(sel)
    ix = np.flatnonzero(sel)
    if len(ix):
        args = features(*[subset(v, ix) for v in (d, h, z, o, n)])
        c = times(args, previous["models"])[previous["name"]]
        design = signals(c, args, subset(q, ix), flow[ix])
        table = variants(c, design, policy["models"])
        for j, i in enumerate(ix):
            y = float(table[policy["name"]][j])
            events[i] = dict(t90=y, onset=float(starts[i]), at=float(starts[i]) + 9.9)
            clocks[i] = {k: float(v[j]) for k, v in table.items() if "/" not in k}
            clocks[i]["selected"] = y
    return events, clocks
