"""Separar confianza en la existencia de cruce y en la fecha sugerida."""

import numpy as np
from rutas216 import ROOT, D, DEV, read, write
from evidencia182 import logistic, apply
from reloj178 import summary, counts
from incertidumbre204 import optics
from datos174 import CENTER


def evidence(x, forecasts, oldtime, oldscore, clocks):
    summaries = [summary(q[:, :39]) for q in forecasts.transpose(1, 0, 2)]
    mu, sd, times, peak, mass = [np.stack(items, 1) for items in zip(*summaries)]
    avg = forecasts.mean(1)
    when = summary(avg[:, :39])[2]
    alt = np.median(times, 1)
    delay = times - oldtime[:, None]
    risks = forecasts[:, :, 38:42]
    cross = -np.log(risks[:, :, 0].clip(1e-6, 1))
    precision = risks[:, :, 1] / (1 - risks[:, :, 0]).clip(0.001)
    # Márgenes físicos relativos en zonas agrupadas. Las dos referencias vistas por separado.
    skin = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    ref = x[:, :, :14].reshape(len(x), 38, 2, 7)
    stain = skin[:, :, :, 1] - skin[:, :, :, 0]
    rel = ref[:, :, :, 1] - ref[:, :, :, 0]
    q = optics(forecasts)
    parts = [
        oldscore,
        oldtime,
        np.ptp(clocks, 1),
        when,
        alt,
        oldtime - when,
        abs(oldtime - when),
        np.ptp(times, 1),
        cross.min(1),
        cross.mean(1),
        cross.std(1),
        precision.min(1),
        precision.mean(1),
        np.abs(delay).mean(1),
        np.abs(delay).max(1),
        sd.mean(1),
        mass.mean(1),
        *q[:, [0, 1, 2, 3, 6, 7, 8, 9, 11, 12, 14, 17]].T,
    ]
    for arm in range(4):
        parts.extend(
            [cross[:, arm], risks[:, arm, 3], precision[:, arm], delay[:, arm]]
        )
    # Ventanas no solapadas para detectar un final que se revierte.
    for j in (0, 1):
        zones = stain - rel[:, :, j, None]
        center = np.median(zones, 2)
        tail = center[:, -4:]
        prev = center[:, -8:-4]
        early = np.median(center[:, :4], 1)
        residual = np.median(zones[:, -4:], 1)
        scale = np.abs(early).clip(0.025)
        parts.extend(
            [
                early,
                tail.mean(1),
                tail.std(1),
                prev.mean(1) - tail.mean(1),
                residual.std(1),
                np.median(residual, 1) / scale,
                np.quantile(residual, 0.8, axis=1) / scale,
                rel[:, -8:, j].std(1),
            ]
        )
    # Cuánto respalda cada red la misma fecha en lugar de sumar votos.
    distance = np.abs(CENTER[None, :] - oldtime[:, None])
    prob = avg[:, :38] / (1 - avg[:, 38:39]).clip(0.001)
    for width in [0.25, 0.50, 1.0]:
        parts.append((prob * np.clip((width + 0.125 - distance) * 4, 0, 1)).sum(1))
    z = np.column_stack(parts).astype(float)
    assert np.isfinite(z).all()
    return dict(
        x=z,
        when=when,
        delay=abs(oldtime - when),
        low=cross.min(1),
        risk=risks[:, :, 3].max(1),
        precision=precision.mean(1),
        oldtime=oldtime,
        oldscore=oldscore,
    )


def fit(a, t, keep):
    pos = np.isfinite(t)
    err = abs(a["oldtime"] - t)
    return [
        logistic(a["x"][sel], y[sel], penalty)
        for sel, y, penalty in [
            (keep, pos, 45),
            (keep & pos, err < 0.50, 80),
            (keep & pos, err < 1, 100),
        ]
    ]


def scores(a, model):
    return np.stack([apply(a["x"], m) for m in model], 1)


def safety(a, s):
    # Los dos estimadores comparten información, se mezclan sin multiplicar odds.
    return 0.65 * s[:, 0] + 0.35 * a["oldscore"][:, 0]


def eligible(a, s, r):
    return (
        (a["oldscore"][:, 0] > r["support"])
        & (a["low"] > r["floor"])
        & (a["risk"] < 0.35)
        & (a["delay"] < r["delta"])
        & (s[:, 1] > r["hit"])
        & (s[:, 2] > 2.0)
        & (a["precision"] > 0.45)
    )


def decide(a, base, s, r):
    score = safety(a, s)
    # Un cruce heredado también necesita corroboración de la segunda generación.
    confirmed = base & (s[:, 0] > r["corroborate"])
    return confirmed | (~base & eligible(a, s, r) & (score > r["bound"]))


def date(a, r):
    # Se limita la revisión para conservar el anclaje en la fecha inicial.
    return a["oldtime"] + np.clip((a["when"] - a["oldtime"]) * r["weight"], -0.15, 0.15)


def predict(x, n, base, t, s, clocks):
    p = read(ROOT / "Regla217.json")
    a = evidence(x, n, t, s, clocks)
    z = scores(a, p["model"])
    return decide(a, base, z, p["rule"]), date(a, p["rule"]), z, safety(a, z)


def development(trial=False):
    from ajustar214 import build, matrix
    from fusion214 import predict as predict214
    from datos186 import transform
    from rutas216 import T, A

    d, t, g = build()
    b, old, s, w = predict214(d, read(D / "Politica.json"))
    xs = []
    out = []
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f:
            xs.append(transform(f["x"]))
            if not trial:
                with np.load(T / f"pred{k}.npz") as pred:
                    assert f["keys"].tolist() == pred["keys"].tolist()
                    out.append(pred["z"])
    n = matrix("pred") if trial else np.concatenate(out)
    return evidence(np.concatenate(xs), n, old, s, d["dates"]), b, t, g


def select(a, b, t, g):
    model = fit(a, t, np.ones(len(t), bool))
    full = scores(a, model)
    cv = np.zeros_like(full)
    for k in DEV:
        i = g != k
        cv[~i] = scores(a, fit(a, t, i))[~i]
    neg = ~np.isfinite(t)
    assert not (b & neg).any()
    fast = t < 3
    slow = (t >= 6) & (t < 8)
    masks = [g == k for k in DEV]

    def utility(sel, v):
        err = abs(t - v)
        return sel.astype(float) * (
            1 - 5 * (err >= 0.5) - 14 * (err >= 1) - np.nan_to_num(err)
        )

    utility0 = utility(b, a["oldtime"])

    def score(y, v):
        change = utility(y, v) - utility0
        return float(
            change.sum()
            + 1.5 * min(0, min(change[m].sum() for m in masks))
            + min(0, change[slow].sum())
            + min(0, change[fast].sum())
        )

    best = -1e8
    count = 0
    values = [cv, full]
    sc = [safety(a, u) for u in values]
    # Exigir que la corroboración conserve al menos el 98 % de las cifras de desarrollo.
    vote = min(float(np.quantile(v[b, 0], 0.02)) for v in values)
    vote = max(0, min(3.0, vote))
    for floor in [0.5, 1.5, 3.0]:
        for delta in [0.30, 0.65]:
            for support in [1.0, 2.0, 3.0]:
                for hit in [0.75, 1.35, 1.95]:
                    r = dict(
                        support=support,
                        floor=floor,
                        delta=delta,
                        hit=hit,
                        corroborate=vote,
                    )
                    maximum = max(
                        float(z[eligible(a, u, r) & neg].max(initial=0))
                        for u, z in zip(values, sc)
                    )
                    r["bound"] = max(2.7, maximum + 0.85)
                    take = [decide(a, b, u, r) for u in values]
                    assert not any((ok & neg).any() for ok in take)
                    for weight in [0.0, 0.15, 0.30, 0.50]:
                        count += 1
                        r["weight"] = weight
                        v = date(a, r)
                        value = min(score(ok, v) for ok in take)
                        if value > best:
                            best = value
                            rule = dict(r)
    v = date(a, rule)
    results = {}
    for label, u in zip(["cv", "refit"], values):
        y = decide(a, b, u, rule)
        results[label] = dict(
            total=counts(t, y, v),
            gained=counts(t, y & ~b, v),
            lost=counts(t, b & ~y, a["oldtime"]),
            slow=counts(t, y & slow, v),
            fast=counts(t, y & fast, v),
            campaigns={str(k): counts(t, y & (g == k), v) for k in DEV},
        )
    return dict(model=model, rule=rule), dict(
        reference=counts(t, b, a["oldtime"]),
        n=count,
        rule=rule,
        utility=best,
        **results,
    )


if __name__ == "__main__":
    import sys

    trial = "--ensayo" in sys.argv
    policy, report = select(*development(trial))
    print(report)
    if not trial:
        write(ROOT / "Regla217.json", policy)
        write(ROOT / "Desarrollo217.json", report)
