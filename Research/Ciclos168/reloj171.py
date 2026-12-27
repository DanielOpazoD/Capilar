"""Dos relojes de referencia y propuestas retrospectivas del tejido."""

import numpy as np
from motores133 import fit, apply
from reconstruir168 import audit_at
from desarrollo139 import summary
from reloj141 import subset


def prepare(c, earlier, flow, u, r, direct):
    q = audit_at(c, r, direct)
    candidates = np.column_stack(
        [earlier, u["causal"], u["instant"], u["level"], u["state"], u["when"]]
    )
    diff = (candidates - c[:, None]).clip(-2, 2)
    near = np.exp(-0.5 * ((0.5 + 0.25 * np.arange(38) - c[:, None]) / 0.50) ** 2)
    near /= near.sum(1, keepdims=True)
    local = (near[:, :, None] * flow).sum(1)
    late = np.tanh((c - 5) * 0.8)
    shape = np.column_stack(
        [*q.values(), u["sd"], local, u["p"], u["unc"], u["domain"]]
    )
    delta = np.column_stack([diff, abs(diff), diff * late[:, None], late])
    return dict(
        compact=delta, trace=np.column_stack([delta, shape, shape * late[:, None]])
    ), q


def proposal(c, q, u, tables, models):
    out = dict(prior154=c, posterior=u["when"].mean(1), causal=u["causal"].mean(1))
    for name, x in tables.items():
        offset = np.mean([apply(x, m[name]) for m in models], 0)
        for gain in (0.45, 0.85, 1.15):
            shift = (gain * offset).clip(-0.55, 0.55)
            # Una señal posterior de recuperación aún activa solo puede retrasar
            # la propuesta base. No mover el tiempo al último cuadro.
            later = (q["excess"] > 1.0) & (q["revised"] < 0) & (out["posterior"] > c)
            shift = np.where(later, np.maximum(shift, 0), shift)
            out[f"{name}/{gain}"] = (c + shift).clip(0.5, 9.75)
    return out


def veto(q, u, c):
    # Continuación superior a la décima residual, en ambos modelos ópticos.
    # Si la fecha contradice las imágenes, abstenerse sin sustituirla por 10 s.
    return (
        (q["excess"] > 1.5)
        & (q["revised"] < -1.4)
        & (u["when"].min(1) > c + 0.65)
        & (u["causal"].min(1) > c + 0.5)
    )


def train(d, u, r, accepted):
    c = d["clock"]
    folds = d["fold"]
    tables, q = prepare(c, d["previousDate"], d["flow"], u, r, False)
    target = (d["t"] - c).clip(-0.9, 0.9)
    weight = 1 + 0.95 * np.exp(-0.5 * ((d["t"] - 7) / 1.6) ** 2)
    models = []
    dates = {}
    for k in np.unique(folds):
        tr = (
            (folds != k)
            & d["ok"]
            & d["persistent"]
            & (d["strict"] | d["previous"] | accepted)
        )
        test = folds == k
        m = {
            name: fit(v[tr], target[tr], weight[tr], 380) for name, v in tables.items()
        }
        models.append(m)
        out = proposal(
            c[test], subset(q, test), subset(u, test), subset(tables, test), [m]
        )
        for name, v in out.items():
            dates.setdefault(name, np.zeros(len(c)))[test] = v
    metrics = {k: summary(d, accepted, v) for k, v in dates.items()}

    def rank(k):
        def utility(v):
            return v["hit"] - 1.8 * v["large"] - 0.9 * v["valid"] * v["mae"]

        return sum(utility(metrics[k][g]) for g in ("all", "slow", "recentSlow"))

    best = max([k for k in dates if "/" in k or k == "prior154"], key=rank)
    return dict(name=best, models=models), metrics


def evaluate(c, old, d, u, r, policy, direct):
    tables, first = prepare(c, old, d["flow"], u, r, direct)
    z = proposal(c, first, u, tables, policy["models"])
    y = z[policy["name"]]
    final = audit_at(y, r, direct)
    return (
        y,
        veto(final, u, y),
        dict(
            base=c,
            previous=old,
            selected=y,
            causal=z["causal"],
            posterior=z["posterior"],
            **final,
        ),
    )
