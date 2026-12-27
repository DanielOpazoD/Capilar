"""Evidencia temporal cromática cruda en las coordenadas del mismo pulpejo."""

import numpy as np
from rutas228 import ROOT, read
from datos174 import CENTER
from reloj178 import summary
from evidencia182 import logistic, apply
from tiempo226 import learn, shift


def traces(x, w):
    tissue = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    ref = x[:, :, :14].reshape(len(x), 38, 2, 7)

    def axis(v):
        return (v[..., 1] - v[..., 0]) - w * (v[..., 1] - v[..., 2])

    # Color por separado, con y sin compensar. Evitar restar dos veces la luz.
    return axis(tissue), axis(ref)


def optical(x, t, w):
    tissue, ref = traces(x, w)
    mid = np.median(tissue[:, :, :5], 2)
    rim = np.median(tissue[:, :, 5:], 2)
    halo, shaft = ref.transpose(2, 0, 1)
    eps = 0.025
    parts = []

    def local(a, delay):
        time = t[:, None] + delay
        weight = np.maximum(0, 1 - np.abs(CENTER - time) / 0.5)
        return (weight * a).sum(1) / weight.sum(1).clip(0.001)

    for v in (mid - shaft, rim - shaft, mid - halo, mid - rim, halo - shaft, mid):
        head = np.median(v[:, :3], 1)
        end = np.median(v[:, -4:], 1)
        noise = np.median(abs(np.diff(v, 2, axis=1)), 1) / 1.65
        sigma = eps + noise
        level = abs(head) + sigma
        prev = local(v, -0.5)
        now = local(v, 0)
        after = local(v, 0.5)
        tail = np.median(v[:, -8:-4], 1) - end
        parts.extend(
            [
                head,
                end,
                end / level,
                noise,
                (head - end) / sigma,
                tail / sigma,
                (prev - after) / sigma,
                (prev - now) / level,
                (now - after) / level,
                (now - end) / level,
                abs(now - end) / sigma,
            ]
        )
    for indices in (np.arange(5), np.arange(5, 13)):
        v = tissue[:, :, indices] - shaft[:, :, None]
        head = np.median(v[:, :3], 1)
        tail = np.median(v[:, -4:], 1)
        parts.extend(
            [
                head.std(1),
                tail.std(1),
                np.median(abs(tail), 1),
                np.median(head - tail, 1) / (np.median(abs(tail), 1) + eps),
            ]
        )
    return np.column_stack(parts).astype(float)


def features(x, n, old, s, z, t2, checks, clocks, w):
    signal = optical(x, t2, w)
    arms = np.concatenate((n[:, :, :42], old[:, :, :42]), 1)
    times = np.stack([summary(p[:, :39])[2] for p in arms.transpose(1, 0, 2)], 1)
    mean = n.mean(1)
    mu, sd, med, peak, mass = summary(mean[:, :39])
    odds = -np.log(arms[:, :, 38].clip(1e-6))
    trust = arms[:, :, 39] / (1 - arms[:, :, 38]).clip(0.001)
    risk = arms[:, :, 41]
    jitter = times - t2[:, None]
    agree = np.abs(jitter)
    weighted = mean[:, :38] / (1 - mean[:, 38, None]).clip(0.001)
    density = (
        weighted * np.clip((0.625 - abs(CENTER[None, :] - t2[:, None])) * 4, 0, 1)
    ).sum(1)
    spread = np.ptp(times, 1)

    def ranges(q):
        return [q.min(1), q.mean(1), q.max(1), q.std(1)]

    basic = np.column_stack(
        [
            s,
            z,
            checks,
            *ranges(odds),
            *ranges(trust),
            *ranges(risk),
            *ranges(agree),
            *ranges(jitter),
            sd,
            mass,
            spread,
            mu - med,
            peak - med,
            med - t2,
            t2,
            abs(med - t2),
            density,
            clocks - t2[:, None],
            np.ptp(clocks, 1),
        ]
    )
    # Corrección del reloj limitada y con interacción por duración.
    delta = np.column_stack(
        [
            jitter.clip(-0.7, 0.7),
            (clocks - t2[:, None]).clip(-0.7, 0.7),
            np.clip(peak - t2, -0.65, 0.65),
        ]
    )
    basis = np.column_stack(
        [delta, abs(delta), np.tanh((t2 - 4.5) / 1.5)[:, None] * delta, t2, sd, density]
    )
    return dict(
        physical=signal,
        basic=basic,
        basis=basis,
        t2=t2,
        med=med,
        odds=odds.min(1),
        near=risk.max(1),
        spread=spread,
        confidence=np.minimum(z[:, 0], s[:, 0]),
        precision=trust.mean(1),
        mass=density,
    )


def fit(a, t, keep, base):
    pos = np.isfinite(t)
    error = abs(t - a["t2"])
    ok = pos & keep
    train = np.column_stack([a["basic"], a["physical"]])
    return dict(
        raw=logistic(a["physical"][keep], pos[keep], 45),
        cross=logistic(train[keep], pos[keep], 55),
        hit=logistic(train[ok], error[ok] < 0.5, 55),
        large=logistic(train[ok], error[ok] < 1.0, 100),
        bias=learn(a["basis"], t, a["t2"], keep & base),
    )


def estimate(a, m):
    train = np.column_stack([a["basic"], a["physical"]])
    return np.column_stack(
        [
            apply(a["physical"], m["raw"]),
            apply(train, m["cross"]),
            apply(train, m["hit"]),
            apply(train, m["large"]),
            shift(a["basis"], m["bias"]),
        ]
    )
