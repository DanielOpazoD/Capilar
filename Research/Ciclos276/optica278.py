"""Aprender simultáneamente nivel, diferencia entre desenlaces e invariancia a cámara."""

import numpy as np
from rutas276 import T, ROOT, BUILD, LAST, write
from reticula264 import labels
from campo277 import reconstruct


def design(f, curved, omit=None, only=None):
    x = reconstruct(f, curved, omit, only).astype(float)
    m = x.reshape(len(x), 19, 2, -1).mean(2)
    return np.column_stack(
        [m.reshape(len(x), -1), np.diff(x, axis=1).std(1), x[:, -6:].std(1)]
    )


def fit(x, y, p, strength, intervention=None):
    mu = x.mean(0)
    sd = x.std(0).clip(0.001)
    a = np.column_stack([((x - mu) / sd).clip(-4, 4), np.ones(len(x))])
    # La etiqueta de entrenamiento es el déficit, no una clase. Igualar
    # trayectorias antes de su separación evita enseñar un cruce prematuro.
    weights = np.where(y[:, :4].mean(1) > 0.25, 1.0, 0.15)
    gram = (a.T * weights) @ a
    rhs = (a.T * weights) @ y
    for u, v, penalty in [
        (p[:, ::2], p[:, 1::2], strength),
        (p[:, :4], p[:, 4:], 1.0),
        (p[:, [0, 1, 4, 5]], p[:, [2, 3, 6, 7]], 1.0),
    ]:
        i, j = u.ravel(), v.ravel()
        b = a[i] - a[j]
        gram += penalty * (b.T @ b)
        rhs += penalty * (b.T @ (y[i] - y[j]))
    if intervention is not None:
        changed = ((intervention - mu) / sd).clip(-4, 4)
        delta = changed - a[:, :-1]
        gram[:-1, :-1] += 2 * (delta.T @ delta)
    gram += np.eye(len(gram)) * (len(a) * 0.03)
    gram[-1, -1] -= len(a) * 0.03
    beta = np.linalg.solve(gram, rhs)
    return dict(mu=mu, sd=sd, beta=beta)


def transform(x, model):
    beta = model["beta"]
    return ((x - model["mu"]) / model["sd"]).clip(-4, 4) @ beta[:-1] + beta[-1]


def summary(f, model, curved=True):
    values = np.stack(
        [transform(design(f, curved, j), model) for j in [None, 0, 1, 2, 3]], axis=1
    )
    level = values[:, 0]
    return np.stack([level, values.min(1), values.max(1)], -1)


def compare(v, y, p):
    i = p[:, ::2].ravel()
    j = p[:, 1::2].ravel()
    gap = (v[j] - v[i])[:, -6:].mean(1)
    actual = (y[j] - y[i])[:, -6:].mean(1)
    near = y[j].min(1) <= 0.11
    s = (v - y)[:, -6:].mean(1)
    score = v[:, -6:].mean(1)
    return dict(
        n=len(i),
        near=int(near.sum()),
        tailMAE=float(np.abs(s[p.ravel()]).mean()),
        errorGap=float(abs(gap - actual).mean()),
        contrast=float(np.median(gap)),
        target=float(np.median(actual)),
        ordered=int((gap > 0).sum()),
        nearOrdered=int((gap[near] > 0).sum()),
        control=int((score[j] < 0.1).sum()),
        positive=int((score[i] < 0.1).sum()),
        common=int(((s[i] * s[j] > 0) & (abs(s[i]) > 0.02) & (abs(s[j]) > 0.02)).sum()),
    )


def load(name):
    f = np.load(T / (name + "277.npy"))
    with np.load(BUILD / "ciclos258" / (name + ".npz")) as b:
        p = b["pairs"]
    return f, labels(name).astype(float), p


def train():
    f, y, p = load("train")
    val, actual, pairs = load("validation")
    scores = {}
    for curved in (False, True):
        a = design(f, curved)
        v = design(val, curved)
        for k in (0, 3, 12):
            model = fit(a, y, p, k)
            pred = transform(v, model)
            label = ("curva" if curved else "plana") + str(k)
            scores[label] = compare(pred, actual, pairs)
            print(label, scores[label], flush=True)
            np.savez(T / (label + ".npz"), **model)
    scores["274"] = compare(np.load(LAST / "validation274.npz")["res"], actual, pairs)
    write(ROOT / "Seleccion278.json", scores)


def freeze(k):
    val, actual, pairs = load("validation")
    report = {}
    for curved, tag in [(True, "curva"), (False, "plana")]:
        model = dict(np.load(T / f"{tag}{k}.npz"))
        np.savez(ROOT / (tag + "278.npz"), **model)
        scores = {}
        for j in range(4):
            scores["sin" + str(j)] = compare(
                transform(design(val, curved, j), model), actual, pairs
            )
            scores["solo" + str(j)] = compare(
                transform(design(val, curved, only=j), model), actual, pairs
            )
        report[tag] = scores
        for name in ["dev", "validation"]:
            out = summary(np.load(T / (name + "277.npy")), model, curved)
            np.save(T / (name + tag + "278.npy"), out)
    write(ROOT / "Referencias278.json", report)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        freeze(int(sys.argv[1]))
    else:
        train()
