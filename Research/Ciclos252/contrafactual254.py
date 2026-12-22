"""Dos predicciones de la cola dadas las mismas observaciones iniciales."""

import numpy as np
from gemelos253 import CUT, twins


def signals(x):
    zones = x[:, :, 14:66].reshape(len(x), 38, 13, 4).astype(float)
    w = 0.1 + zones[:, :, :, 3:].clip(0, 1)
    skin = (zones[:, :, :, :3] * w).sum(2) / w.sum(2)
    core = (zones[:, :, :5, :3] * w[:, :, :5]).sum(2) / w[:, :, :5].sum(2)
    halo = x[:, :, :3]
    shaft = x[:, :, 7:10]

    def chroma(a):
        return a[:, :, 1] - a[:, :, 0]

    # RGB logarítmico en unidades del atlas, con dos referencias espaciales.
    return np.stack(
        [
            chroma(skin - shaft),
            chroma(skin - halo),
            chroma(core - shaft),
            (skin - shaft)[:, :, 1],
            (skin - shaft)[:, :, 2],
            chroma(skin),
            skin[:, :, 1],
        ],
        2,
    )


def inputs(x):
    y = signals(x)
    blocks = [
        y[:, i:j].mean(1)
        for i, j in ((0, 2), (2, 6), (6, 10), (10, 14), (14, 18), (18, 22))
    ]
    z = y[:, CUT:].reshape(len(y), 4, 4, -1).mean(2)
    p = np.column_stack(
        [
            *blocks,
            y[:, :CUT].std(1),
            np.diff(y[:, :CUT], axis=1).std(1),
            np.median(x[:, :CUT, :14], 1),
            x[:, :CUT, 17:66:4].mean((1, 2)),
        ]
    )
    return p, z.reshape(len(y), -1)


def learn(x, pairs):
    # La base predictora es literalmente idéntica para los dos brazos.
    a, b = twins(x, pairs)
    p, u = inputs(a)
    _, v = inputs(b)
    mu = p.mean(0)
    sd = p.std(0).clip(1e-4)
    h = np.column_stack([np.ones(len(p)), ((p - mu) / sd).clip(-4, 4)])
    mid = (u + v) * 0.5
    diff = u - v
    penalty = np.diag([0] + [1] * (h.shape[1] - 1))

    def ridge(y, w):
        return np.linalg.solve(h.T @ h + w * len(p) * penalty, h.T @ y)

    center = ridge(mid, 0.025)
    delta = ridge(diff, 0.5)
    err = np.vstack([u - h @ (center + 0.5 * delta), v - h @ (center - 0.5 * delta)])
    # Una matriz para las 4 ventanas por 7 señales, regularizada por ruido de lectura.
    cov = np.cov(err.T)
    cov = 0.98 * cov + 0.02 * np.diag(np.diag(cov)) + np.eye(len(cov)) * 0.003**2
    return dict(mu=mu, sd=sd, center=center, delta=delta, cov=cov)


def forecast(x, m):
    p, tail = inputs(x)
    h = np.column_stack([np.ones(len(p)), ((p - m["mu"]) / m["sd"]).clip(-4, 4)])
    mid = h @ m["center"]
    diff = h @ m["delta"]
    return mid + 0.5 * diff, mid - 0.5 * diff, tail


def evidence(x, m):
    yes, no, y = forecast(x, m)
    d = yes - no
    r = y - (yes + no) * 0.5

    def signed(cols):
        inv = np.linalg.inv(m["cov"][cols][:, cols])
        axis = d[:, cols] @ inv
        sep = np.sqrt((axis * d[:, cols]).sum(1).clip(1e-10))
        gain = (axis * r[:, cols]).sum(1)
        return gain, sep

    ll, gap = signed(np.arange(y.shape[1]))
    # El último segundo y cada bloque se pueden eliminar sin volver a entrenar.
    blocks = np.arange(y.shape[1]) // 7
    left = np.column_stack([signed(np.where(blocks != i)[0])[0] for i in range(4)])
    best = np.minimum(np.mean((yes - y) ** 2, 1), np.mean((no - y) ** 2, 1)) ** 0.5
    gain = ll / gap
    return np.column_stack(
        [
            gain,
            gap,
            ll,
            left.min(1),
            left.max(1),
            left.std(1),
            best,
            signed(np.where(blocks == 3)[0])[0],
            signed(np.where(np.arange(len(blocks)) % 7 < 3)[0])[0],
        ]
    )
