"""Puntuar por separado existencia del cruce, reloj condicional y error de fecha."""

import numpy as np
from rutas210 import M, read
from fusion208 import inputs as old_inputs, predict as old_predict
from reloj178 import summary
from evidencia182 import logistic, apply, logit
from datos174 import CENTER
from decision177 import normalize
from confirmar211 import combined
from incertidumbre204 import optics


def probability(v):
    return 1 / (1 + np.exp(-np.clip(v, -40, 40)))


def inputs(a, z, err, old, net, hz, n207, spatial, n213, seq):
    last = old_inputs(a, z, err, old, net, hz, n207, spatial)
    b208, t208, s208 = old_predict(last, read(M / "Politica.json"))
    b202, t202, s202 = last["accepted"], last["previous"], last["priorScore"]
    avg = n213.mean(1)
    separated = n213[:, 2:].mean(1)
    single = n213[:, :2].mean(1)
    q207 = n207.mean(1)
    q201 = net.mean(1)
    stats = [summary(p[:, :39]) for p in (q201, q207, single, separated, avg)]
    dates = np.stack([t202, t208, stats[2][2], stats[3][2]], 1)
    center = np.median(dates, 1)
    divergence = np.abs(dates - center[:, None])
    posterior = normalize(avg[:, :38])
    fast = posterior[:, CENTER < 3].sum(1)
    slow = posterior[:, (CENTER >= 6) & (CENTER < 8)].sum(1)
    margin = optics(n213)
    evidence = combined(seq, hz)
    best = evidence.argmax(1)
    row = np.arange(len(seq))
    seqdate = seq[row, best, 1]
    end = seq[:, -1]
    p, n, f, o, early, hn, hf, ho, hm = a["support"].T
    global_stats = [
        *s202.T,
        *s208.T,
        fast,
        slow,
        center,
        divergence.max(1),
        *divergence.T,
        logit(p),
        hn,
        hf,
        hm,
        *a["optical"].T,
        evidence[row, best],
        evidence[:, -1],
        abs(seqdate - center),
        abs(end[:, 1] - center),
        end[:, 2],
        end[:, 3],
        spatial[:, 0],
        spatial[:, 2],
        spatial[:, 6],
        spatial[:, 17],
        *margin[:, [0, 1, 2, 6, 7, 8, 11, 14, 17]].T,
        *n213[:, :, 38:42].std(1).T,
    ]
    for q, (mu, width, med, _, mass) in zip(
        (q201, q207, single, separated, avg), stats, strict=True
    ):
        global_stats.extend(
            [
                logit(1 - q[:, 38]),
                q[:, 39],
                q[:, 40],
                width,
                mass,
                abs(med - center),
                mu - med,
            ]
        )
    features = np.column_stack(global_stats)
    # El reloj no ve el desenlace. Aprender la probabilidad de acertar a cada margen
    # comparando cada fecha con las distribuciones condicionales de los demás.
    local = []
    for i, date in enumerate(dates.T):
        cols = [
            date - center,
            divergence[:, i],
            abs(date - a["when"]),
            abs(date - seqdate),
            abs(date - end[:, 1]),
        ]
        for q in [q201, q207, single, separated]:
            w = normalize(q[:, :38])
            dist = np.abs(CENTER[None, :] - date[:, None])
            cols.extend(
                [
                    (dist * w).sum(1),
                    (w * np.clip((0.625 - dist) * 4, 0, 1)).sum(1),
                    (w * np.clip((1.125 - dist) * 4, 0, 1)).sum(1),
                ]
            )
        arm = np.broadcast_to(np.eye(4)[i], dates.shape)
        local.append(
            np.column_stack(
                [
                    *cols,
                    arm,
                    arm * fast[:, None],
                    arm * slow[:, None],
                    arm * s202[:, 1, None],
                    arm * s208[:, 1, None],
                ]
            )
        )
    # Evitar un veto universal por una única red. Mantener un control de cruce común.
    eligible = (
        last["eligible"]
        | b208
        | (
            (p > 0.47)
            & (hf > 0.36)
            & (hm > 0.34)
            & (divergence.max(1) < 0.58)
            & (abs(center - a["when"]) < 0.85)
            & (stats[-1][4] > 0.48)
        )
    )
    absence = np.column_stack([q201[:, 38], q207[:, 38], avg[:, 38]])
    return dict(
        features=features,
        local=np.stack(local, 1),
        dates=dates,
        b202=b202,
        b208=b208,
        eligible=eligible,
        guard=np.median(absence, 1),
        fast=fast,
        slow=slow,
        previous=s202[:, 0],
        trust=avg[:, 39],
        near=avg[:, 41],
        seq=seqdate,
    )


def design(d):
    f = d["features"]
    return np.concatenate(
        [np.broadcast_to(f[:, None], (len(f), 4, f.shape[1])), d["local"]], 2
    ).reshape(len(f) * 4, -1)


def fit(d, t, sel, x):
    valid = sel & np.isfinite(t)
    err = abs(d["dates"] - t[:, None])
    mask = np.repeat(valid, 4)
    return dict(
        cross=logistic(d["features"][sel], np.isfinite(t[sel]), 25),
        clocks=[
            logistic(x[mask], (err[valid] < v).ravel(), 55) for v in [0.25, 0.50, 1.0]
        ],
    )


def scores(d, policy, x):
    cross = apply(d["features"], policy["cross"])
    logits = np.stack([apply(x, m).reshape(len(cross), 4) for m in policy["clocks"]], 2)
    return np.column_stack([cross, logits.reshape(len(cross), 12)])


def estimate(d, s, temperature):
    z = s[:, 1:].reshape(len(s), 4, 3)
    p = probability(z)
    # Criterio continuo que da prioridad a acertar dentro de medio segundo.
    merits = p[:, :, 0] + 3 * p[:, :, 1] + 5 * p[:, :, 2]
    raw = np.exp((merits - merits.max(1, keepdims=True)) / temperature)
    raw[:, 0] *= 1 + 1.5 * d["b202"]
    raw[:, 1] *= 1 + d["b208"]
    w = raw / raw.sum(1, keepdims=True)
    proposal = (w * d["dates"]).sum(1)
    # En tomas ya aceptadas limitar el desplazamiento durante la fusión.
    anchor = d["dates"][:, 0]
    point = np.where(
        d["b202"], anchor + (proposal - anchor).clip(-0.18, 0.18), proposal
    )
    return point, (w[:, :, None] * z).sum(1), w


def screen(d, accuracy, r):
    credible = (d["guard"] < r["guard"]) & (d["trust"] > 0.25) & (d["near"] < 0.25)
    rescue = (
        d["eligible"]
        & credible
        & (accuracy[:, 1] > r["hit"])
        & (accuracy[:, 2] > r["safe"])
    )
    return (d["b202"] & (accuracy[:, 2] > r["veto"])) | rescue


def take(d, s, accuracy, r):
    return screen(d, accuracy, r) & (s[:, 0] > r["cross"])


def predict(d, policy):
    s = scores(d, policy["model"], design(d))
    t, acc, w = estimate(d, s, policy["temperature"])
    from correccion214 import basis, apply as correct

    t = correct(basis(d, t), policy["shift"], t)
    return take(d, s, acc, policy["rule"]), t, np.column_stack([s[:, 0], acc]), w
