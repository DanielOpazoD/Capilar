"""Regresión del residuo sólo después de confirmar. Referencias ópticas separadas."""

import numpy as np
from reloj141 import integrated, align, inputs, subset, sigmoid
from motores133 import fit, apply
from referencias144 import merge


def cues(old, h, z, o):
    center, mix, x, dates = inputs(h, old)
    d, unc, w = merge(z, o)
    prob = sigmoid(z["vote"])
    v = (w * prob).sum(1)
    adjusted = align(d, (z["hybrid"] * w[:, :, :, None]).sum(1))
    quality = 1 / (1 + (unc / 0.055) ** 2)
    optical = quality * sigmoid((0.10 - adjusted) / 0.018) + (1 - quality) * v
    phases = integrated(0.5 * v + 0.5 * optical)
    # La incertidumbre y la diferencia entre fuentes se leen en la zona de
    # transición observada, sin centrar con la fecha real.
    focus = v * (1 - v) + 0.002
    focus = focus / focus.sum(1, keepdims=True)
    branch = np.column_stack([integrated(prob[:, j]) for j in range(4)])
    aux = np.column_stack(
        [
            branch,
            integrated(v),
            integrated(optical),
            phases,
            integrated(sigmoid((0.1 - d) / 0.018)),
        ]
    )
    near = lambda q: (focus * q).sum(1)
    offsets = (aux - center[:, None]).clip(-1.5, 1.5)
    extra = np.column_stack(
        [
            offsets,
            abs(offsets),
            near(unc),
            near(np.gradient(d, 0.25, axis=1)),
            near(abs(z["level"][:, 0] - z["level"][:, 1])),
            near(abs(d - adjusted)),
            near(o["dispute"]),
            near(o["step"]),
            near(quality),
            branch.std(1),
            (focus[:, None] * w).sum(2),
        ]
    )
    enriched = np.column_stack([x, extra, extra * np.tanh((center - 5) * 0.8)[:, None]])
    return center, mix, phases, branch, x, enriched


def estimate(args, models):
    c, mix, p, branch, x, rich = args
    base = np.mean([apply(x, r["base"]) for r in models], 0).clip(-0.6, 0.6)
    residual = np.mean([apply(rich, r["rich"]) for r in models], 0).clip(-0.65, 0.65)
    lean = 0.12 * (mix - c).clip(-0.8, 0.8)
    hybrid = 0.12 * (p - c).clip(-0.8, 0.8)
    out = dict(
        prior=c,
        legacy=c + lean + 0.70 * base,
        halo=branch[:, 0],
        shaft=branch[:, 1],
        tissue=branch[:, 2],
        joint=branch[:, 3],
        weighted=p,
    )
    for gain in (0.45, 0.7, 1.0):
        for frac in (0.0, 0.5, 1.0):
            out[f"{gain}/{frac}"] = c + (
                lean * (1 - frac) + hybrid * frac + gain * residual
            ).clip(-0.65, 0.65)
    return {k: v.clip(0.5, 9.75) for k, v in out.items()}


def train(old, h, z, o, confirmed):
    from desarrollo139 import summary

    take = np.flatnonzero(confirmed & old["ok"])
    args = cues(*[subset(a, take) for a in (old, h, z, o)])
    center, mix, p, branch, x, rich = args
    group = old["fold"][take]
    t = old["t"][take]
    weight = 1 + 1.8 * np.exp(-0.5 * ((t - 7) / 1.6) ** 2)
    table = {}
    models = []
    for j in np.unique(group):
        tr = group != j
        y = (t - center).clip(-0.85, 0.85)
        m = dict(
            base=fit(x[tr], y[tr], weight[tr], 480.0),
            rich=fit(rich[tr], y[tr], weight[tr], 630.0),
        )
        models.append(m)
        for key, values in estimate([x[~tr] for x in args], [m]).items():
            table.setdefault(key, np.zeros(len(confirmed)))[take[~tr]] = values
    result = {k: summary(old, confirmed, v) for k, v in table.items()}

    def utility(k):
        def part(r):
            return r["hit"] - 2 * r["large"] - r["valid"] * (r["mae"] or 0)

        r = result[k]
        return part(r["all"]) + part(r["slow"]) + part(r["recentSlow"])

    name = max([k for k in result if "/" in k or k == "legacy"], key=utility)
    return dict(name=name, models=models), dict(choice=name, results=result)


def finish(accepted, starts, old, h, z, o, clock):
    events = [None] * len(starts)
    details = [None] * len(starts)
    ix = np.flatnonzero(accepted)
    if len(ix):
        args = cues(*[subset(data, ix) for data in (old, h, z, o)])
        variants = estimate(args, clock["models"])
        for j, i in enumerate(ix):
            out = float(variants[clock["name"]][j])
            events[i] = dict(t90=out, onset=float(starts[i]), at=float(starts[i]) + 9.9)
            details[i] = {k: float(t[j]) for k, t in variants.items() if "/" not in k}
    return events, details
