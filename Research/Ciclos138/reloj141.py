"""Estimación retrospectiva exclusivamente para índices ya confirmados."""

import numpy as np
from motores133 import fit, apply
from evidencia108 import sigmoid
from proyeccion138 import HORIZONS

AXIS = 0.5 + 0.25 * np.arange(38)


def align(d, forecast):
    # Cada valor actual recibe sólo los pronósticos cuyo horizonte ya venció.
    total = d.copy() * 2
    mass = np.full(d.shape, 2.0)
    for j, h in enumerate(HORIZONS):
        old = forecast[:, :-h, j]
        gap = np.abs(d[:, h:] - old)
        # La discrepancia en el último segundo rebaja su contribución.
        c = np.cumsum(np.pad(gap, ((0, 0), (1, 0))), 1)
        k = np.arange(1, c.shape[1])
        avg = (c[:, k] - c[:, np.maximum(0, k - 4)]) / np.minimum(4, k)
        w = (1 / (1 + (avg / 0.045) ** 2)) * (4 / h) ** 0.5
        total[:, h:] += old * w
        mass[:, h:] += w
    return total / mass


def integrated(prob):
    # Tiempo previo al cruce bajo una distribución suave, con corrección trapezoidal.
    return 0.5 + 0.25 * (
        (1 - prob[:, 1:-1]).sum(1) + 1 - 0.5 * (prob[:, 0] + prob[:, -1])
    )


def subset(z, ix):
    return {k: a[ix] for k, a in z.items()}


def inputs(z, legacy):
    d = z["level"].mean(1).astype(float)
    prob = sigmoid(z["vote"]).mean(1)
    full = z["level"][:, :2].mean(1)
    hybrid = z["hybrid"].mean(1)
    h = align(d, hybrid)
    exp = align(d, z["exp"].mean(1))
    net = align(d, z["neural"].mean(1))
    p = integrated(prob)
    s = integrated(sigmoid(z["stable"]).mean(1)) - 0.5

    def date(v):
        return integrated(sigmoid((0.10 - v) / 0.018))

    # La trayectoria híbrida se coteja con el cambio que efectivamente llegó.
    mix = integrated(0.48 * prob + 0.52 * sigmoid((0.10 - h) / 0.018))
    prior = legacy["priorDates"].astype(float)
    center = prior[:, 0]
    dates = np.column_stack(
        [
            prior,
            legacy["previousDate"],
            p,
            s,
            date(d),
            date(h),
            date(full),
            date(exp),
            date(net),
            mix,
        ]
    )
    departure = (dates - center[:, None]).clip(-1.65, 1.65)
    transition = sigmoid((0.10 - h) / 0.02)
    focus = transition * (1 - transition) + 0.002
    focus /= focus.sum(1, keepdims=True)

    def near(x):
        return (focus * x).sum(1)

    features = [
        departure,
        abs(departure),
        center,
        near(h - d),
        near(full - d),
        near(abs(h - d)),
        near(prob),
        near(z["sigma"].mean(1)),
        near(z["level"].std(1)),
        near(z["weight"].mean((1, 3))),
        near(np.gradient(h, 0.25, axis=1)),
        prob[:, -1],
        d[:, -3:].mean(1),
    ]
    for a in [legacy["posterior"], legacy["density"]]:
        mean = a @ AXIS
        features.extend(
            [mean - center, np.sqrt(np.maximum(0, a @ (AXIS**2) - mean**2)), a.max(1)]
        )
    x = np.column_stack(features)
    x = np.column_stack([x, x * np.tanh(0.8 * (center - 5))[:, None]])
    return center, mix, x, dates


def candidates(z, legacy, models):
    center, mix, x, dates = inputs(z, legacy)
    # Correcciones acotadas para limitar el impacto de una mala extrapolación.
    learned = np.mean([apply(x, m) for m in models], 0).clip(-0.6, 0.6)
    out = dict(
        prior=center,
        hybrid=mix,
        neural=dates[:, -2],
        exponential=dates[:, -3],
        measured=dates[:, 12],
        previous=legacy["previousDate"],
    )
    for gain in (0.12, 0.3, 0.55):
        for residual in (0.0, 0.35, 0.7, 1.0):
            adjustment = gain * (mix - center).clip(-0.8, 0.8) + residual * learned
            out[f"{gain}/{residual}"] = center + adjustment.clip(-0.65, 0.65)
    return {k: a.clip(0.5, 9.75) for k, a in out.items()}


def fit_clocks(z, data, t):
    center, mix, x, _ = inputs(z, data)
    # Estimar una corrección regularizada a partir de recuperaciones confirmadas.
    # Se suaviza el foco de 6–8 s sin truncar las colas.
    weight = 1 + 1.8 * np.exp(-0.5 * ((t - 7) / 1.6) ** 2)
    return fit(x, (t - center).clip(-0.85, 0.85), weight, 480.0)


def train(z, data, confirmed):
    from desarrollo139 import summary

    take = np.flatnonzero(confirmed & data["ok"])
    assert len(take) > 40
    folds = data["fold"][take]
    out = {}
    models = []
    for k in np.unique(folds):
        fit_ix = take[folds != k]
        test_ix = take[folds == k]
        model = fit_clocks(subset(z, fit_ix), subset(data, fit_ix), data["t"][fit_ix])
        models.append(model)
        for name, values in candidates(
            subset(z, test_ix), subset(data, test_ix), [model]
        ).items():
            out.setdefault(name, np.zeros(len(confirmed)))[test_ix] = values
    reports = {k: summary(data, confirmed, v) for k, v in out.items()}

    def utility(k):
        def part(r):
            return r["hit"] - 1.5 * r["large"] - 0.85 * r["valid"] * (r["mae"] or 0)

        m = reports[k]
        return part(m["all"]) + 2 * part(m["slow"]) + part(m["recentSlow"])

    choice = max([k for k in reports if "/" in k], key=utility)
    return dict(name=choice, models=models), dict(choice=choice, results=reports)


def time_after_confirmation(accept, z, old, policy):
    indices = np.flatnonzero(accept)
    if not len(indices):
        return []
    vals = candidates(subset(z, indices), subset(old, indices), policy["models"])
    return [
        dict(
            row=int(i),
            t90=float(vals[policy["name"]][j]),
            clocks={
                k: float(vals[k][j])
                for k in ("prior", "neural", "exponential", "hybrid", "measured")
            },
        )
        for j, i in enumerate(indices)
    ]
