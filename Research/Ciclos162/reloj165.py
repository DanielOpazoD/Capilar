"""Reconstruir T90 a partir de confirmaciones posteriores alineadas, solo tras admisión."""

import numpy as np
from motores133 import fit, apply
from reloj141 import integrated, sigmoid, subset
from desarrollo139 import summary


def retrospective(r):
    # Para las ventanas con observaciones suficientes se vuelve al tiempo
    # al que se refería cada salida de la red. No rellenar el futuro ausente.
    now = sigmoid(r["vote"]).astype(float)
    merged = now.copy()
    mass = np.ones_like(now)
    for k, lag, w in [("half", 2, 1.5), ("one", 4, 2.0)]:
        merged[:, :, :-lag] += w * sigmoid(r[k][:, :, lag:])
        mass[:, :, :-lag] += w
    return merged / mass


def clocks(c, d, r):
    later = retrospective(r)
    instant = sigmoid(r["vote"])

    def times(z):
        return np.column_stack([integrated(z[:, j]) for j in range(4)])

    delayed = times(later)
    normal = times(instant)
    first = times(sigmoid(d["vote"]))
    levels = times(sigmoid((0.1 - r["level"]) / 0.018))
    focus = np.exp(-0.5 * ((0.5 + 0.25 * np.arange(38) - c[:, None]) / 0.65) ** 2)
    focus /= focus.sum(1, keepdims=True)
    near = (focus[:, :, None] * d["flow"]).sum(1)
    velocity = (focus[:, None] * np.gradient(r["level"], 0.25, axis=2)).sum(2)
    scale = (focus[:, None] * r["sigma"]).sum(2)
    revision = (focus[:, None] * abs(instant - later)).sum(2)

    def build(ix):
        tick = np.column_stack([a[:, ix] for a in (delayed, normal, levels, first)])
        diff = (tick - c[:, None]).clip(-1.5, 1.5)
        return np.column_stack(
            [
                diff,
                abs(diff),
                near,
                velocity[:, ix],
                scale[:, ix],
                revision[:, ix],
                delayed[:, ix].std(1),
                np.tanh((c - 5) * 0.85),
                diff * np.tanh((c - 5) * 0.85)[:, None],
            ]
        )

    return dict(raw=build([0, 2]), adaptive=build([0, 1, 2, 3])), {
        "frozen": c,
        "instant": normal[:, ::2].mean(1),
        "delayed": delayed[:, ::2].mean(1),
        "restored": delayed[:, 1::2].mean(1),
    }


def variants(table, models, baseline):
    out = baseline.copy()
    c = out["frozen"]
    for k, x in table.items():
        s = np.mean([apply(x, m[k]) for m in models], 0).clip(-0.35, 0.35)
        for gain in (0.45, 0.8, 1.0):
            # Proteger los lentos contra un adelanto sin respaldo de ambos
            # relojes independientes. El estado de cruce no se reabre.
            step = gain * s
            for mode in ("free", "guard"):
                extra = step
                if mode == "guard":
                    ok = (baseline["delayed"] < c) & (baseline["instant"] < c)
                    extra = np.where((c >= 5) & (step < 0) & ~ok, 0, step)
                out[f"{k}/{mode}/{gain}"] = (c + extra).clip(0.5, 9.75)
    return out


def train(d, r, sel):
    ix = np.flatnonzero(sel & d["ok"])
    c = d["clock"][ix]
    tables, base = clocks(c, subset(d, ix), subset(r, ix))
    folds = d["fold"][ix]
    truth = d["t"][ix]
    target = (truth - c).clip(-0.75, 0.75)
    # Dar peso al entorno del umbral de error y a las curvas lentas.
    weights = (
        1
        + 1.25 * np.exp(-0.5 * ((truth - 7) / 1.5) ** 2)
        + 0.65 * np.exp(-0.5 * ((abs(target) - 0.48) / 0.15) ** 2)
    )
    models = []
    out = {}
    for j in np.unique(folds):
        tr = folds != j
        model = {
            k: fit(x[tr], target[tr], weights[tr], 520.0) for k, x in tables.items()
        }
        models.append(model)
        for name, value in variants(
            subset(tables, ~tr), [model], subset(base, ~tr)
        ).items():
            out.setdefault(name, np.zeros(len(sel)))[ix[~tr]] = value
    report = {k: summary(d, sel, v) for k, v in out.items()}

    def rank(k):
        def value(t):
            return t["hit"] - 2 * t["large"] - 0.65 * t["valid"] * t["mae"]

        return sum(value(report[k][s]) for s in ("all", "slow", "recentSlow"))

    best = max([k for k in report if k == "frozen" or "/" in k], key=rank)
    return dict(name=best, models=models), report


def finish(mask, starts, c, d, r, policy):
    events = [None] * len(mask)
    records = events.copy()
    ix = np.flatnonzero(mask)
    if len(ix):
        tables, base = clocks(c[ix], subset(d, ix), subset(r, ix))
        choices = variants(tables, policy["models"], base)
        use = policy["name"]
        for j, i in enumerate(ix):
            y = float(choices[use][j])
            records[i] = {k: float(v[j]) for k, v in choices.items() if "/" not in k}
            records[i].update(
                selected=y,
                withoutRestore=float(choices[use.replace("adaptive", "raw")][j]),
            )
            events[i] = dict(t90=y, onset=float(starts[i]), at=float(starts[i]) + 9.9)
    return events, records
