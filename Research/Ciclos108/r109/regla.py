"""Riesgo de una fecha adicional. División completa por serie y por mano."""

import numpy as np
from evidencia108 import features, aligned, initial, update, selection, sigmoid, AXIS


def candidates(a, out):
    u = features(a, out)
    bounds = out[10].mean(1)
    conf = sigmoid(out[11]).mean(1)
    dates = np.median(out[3], axis=1)
    votes = u["curve"]
    dispersion = out[3].std(1)
    odd = out[7].mean(1)
    ok = (votes > 0.68) & (AXIS[None, :] >= u["median"][:, None] - 0.125)
    # Evitar un mínimo aislado, favoreciendo prefijos que concuerdan entre sí.
    score = (
        bounds[:, :, 1]
        + 0.5 * dispersion
        + 0.25 * abs(dates - u["median"][:, None])
        + 0.3 * (1 - conf[:, :, 1])
    )
    score = np.where(ok, score, 1.0e5)
    idx = score.argmin(1)
    idx = np.where(ok.any(1), idx, 37)
    row = np.arange(len(idx))
    best = dates[row, idx]
    # Combinar dos relojes independientes en el sentido algorítmico.
    prior = a.v[:, 1]
    robust = np.median(np.column_stack([best, u["late"], prior, u["median"]]), 1)
    choice = np.where(
        u["median"] < 6, 0.6 * prior + 0.4 * robust, 0.5 * (best + u["late"])
    )
    ring, shaft = a.x[:, :, 178:185], a.x[:, :, 185:192]
    discord = np.abs(ring[:, :, :3] - shaft[:, :, :3]).mean(2)
    dates4 = out[3][:, :, -1].reshape(len(ring), 4, 3).mean(2)
    risk = np.column_stack(
        [
            choice,
            np.abs(dates4[:, 0] - dates4[:, 1]),
            discord.mean(1),
            aligned(discord, choice),
            np.minimum(ring[:, :, 6], shaft[:, :, 6]).mean(1),
            u["risk"],
            bounds[row, idx, 1],
            bounds[row, idx, 0],
            conf[row, idx, 1],
            conf[row, idx, 0],
            u["spread"],
            u["width"],
            u["dist"],
            u["gap"],
            u["near"],
            u["stable"],
            u["quality"],
            u["prior"],
            u["safe"],
            u["tail"],
            abs(best - u["late"]),
            abs(choice - prior),
            u["scatter"],
            a.v[:, 15],
        ]
    )
    stratum = np.digitize(choice, [4.0, 6.0])
    support = aligned(votes, choice, 0.5)
    margin = (
        0.68 * u["safe"]
        + 0.32 * u["support"]
        + 0.85 * u["prior"]
        + 0.75 * u["quality"]
        + 0.4 * odd[row, idx]
    )
    margin -= 1.1 * u["agreement"] + 0.45 * u["stable"]
    eligible = (
        ok.any(1)
        & (support > 0.33)
        & (u["tail"] < 0.115)
        & (u["dist"] < 0.78)
        & (u["quality"] > -0.85)
        & (u["vote"] > -0.7)
        & (choice >= 1)
        & (choice <= 9.55)
    )
    return risk, choice, stratum, margin, eligible


def fit(x, y):
    # Pérdidas truncadas solo para ajustar la regresión. Auditoría sin truncamiento.
    mu = x.mean(0)
    sd = x.std(0).clip(0.01)
    z = ((x - mu) / sd).clip(-3.0, 3.0)
    y = y.clip(0, 1.5)
    b = np.linalg.solve(z.T @ z + 100 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return dict(mu=mu.tolist(), sd=sd.tolist(), b=b.tolist(), bias=float(y.mean()))


def predict(x, p):
    return (((x - p["mu"]) / p["sd"]).clip(-3.0, 3.0) @ p["b"] + p["bias"]).clip(
        0.08, 1.50
    )


def partition(seeds):
    # Un lote de calibración por partición. La semilla solo se usa para agrupar.
    groups = np.unique(seeds // 1000, return_inverse=True)[1]
    assert set(groups) == set(range(12))
    return groups


def table(ev, models):
    x, t, band, q, ok = ev
    scores = np.stack([predict(x, m) for m in models])
    err = scores.mean(0) + scores.std(0)
    return t, band, q - 5 * err, ok & (err < np.where(band == 2, 0.395, 0.285)), err


def limits(v, controls):
    _, b, q, eligible, _ = v
    m = controls & eligible
    # Solo la población de abstenciones del lector previo es candidata a una nueva cifra.
    peak = q[m].max(initial=0.0)
    return [
        float(max(peak - 1.4, 2.25, q[m & (b == j)].max(initial=0.0))) + 0.90
        for j in range(3)
    ]


def issue(v, old, cuts):
    t, b, q, ok, _ = v
    return np.where(ok & (q > np.array(cuts)[b]) & (old < 0), t, old)


def learn(a, before, out, t, shifts, split):
    ev = candidates(a, out)
    x, choice, band, _, _ = ev
    old, _ = initial(before, a)
    controls = (t < 0) | (t + shifts > 9.9)
    groups = partition(split)
    loss = abs(t - choice)

    def train(m):
        return fit(x[m & ~controls], loss[m & ~controls])

    # Validación exterior por lote. En los once restantes se estiman once
    # regresiones excluyendo un lote adicional. No se escoge entre hiperparámetros.
    folds = []
    worst = np.zeros(3)
    for g in range(12):
        outside = groups == g
        training = ~outside
        inner = [train(training & (groups != h)) for h in range(12) if h != g]
        v = table(ev, inner)
        cuts = limits(v, controls & training & (old < 0))
        worst = np.maximum(worst, limits(v, controls & outside & (old < 0)))
        new = (issue(v, old, cuts) > 0) & (old < 0) & outside
        folds.append(
            dict(
                fold=g,
                n=int(outside.sum()),
                added=int(new.sum()),
                fp=int((new & controls).sum()),
                hit=int((new & ~controls & (loss < 0.5)).sum()),
                error=float(loss[new & ~controls].mean())
                if (new & ~controls).any()
                else None,
            )
        )
    models = [train(groups != g) for g in range(12)]
    v = table(ev, models)
    cuts = np.maximum(worst, limits(v, controls & (old < 0))).tolist()
    # Penalizar el extremo observado entre lotes, incluso el peor control
    # evaluado con modelos que nunca lo vieron.
    available = not any(f["fp"] for f in folds)
    options = [(dict(cuts=[1e6] * 3), old)]
    if available:
        options.append((dict(cuts=cuts), issue(v, old, cuts)))
    p, r = selection(old, t, options)
    p["models"] = models
    r.update(
        folds=folds,
        available=available,
        initialCuts=cuts,
        eligible=int(v[3].sum()),
        eligibleControls=int((v[3] & controls).sum()),
    )
    return p, r


def apply(a, before, out, p):
    v = table(candidates(a, out), p["models"])
    return update(
        a,
        before,
        issue(v, initial(before, a)[0], p["cuts"]),
        "riesgo de fecha y cruce por prefijo",
    )
