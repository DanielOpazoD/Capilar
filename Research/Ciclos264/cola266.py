"""Evidencia temporal de cruce en zonas con errores correlacionados."""

import numpy as np
from scipy.special import expit
from rutas264 import T, ROOT, LAST, write
from reticula264 import labels
from evidencia182 import logistic, apply
from sklearn.metrics import roc_auc_score


def signals(obs):
    # Ningún canal usa el color al cortar la grabación como definición de reposo.
    gr = obs[:, :, :, 1]
    shaft = obs[:, :, :, 0]
    raw = gr / np.hypot(0.03, gr[:, :2].mean(1)[:, None, :])
    rel = shaft / np.hypot(0.03, shaft[:, :2].mean(1)[:, None, :])
    return np.stack([obs[:, :, :, 2], raw, rel], 3)


def features(obs):
    z = signals(obs)
    y = np.median(z, 2)
    spread = np.median(abs(z - y[:, :, None, :]), 2)
    diff = np.diff(y, axis=1)
    # Recuperación visible, pendiente y falta de acuerdo, en el mismo intervalo de cada escena.
    parts = [
        y[:, :3].mean(1),
        spread.mean(1),
        diff.std(1),
        np.diff(y, n=2, axis=1).std(1),
    ]
    for j in [0, 8, 16, 20, 22, 24, 26, 28, 30, 32, 34]:
        cut = slice(j, j + 4)
        block = z[:, cut]
        start = block[:, :2].mean(1)
        end = block[:, 2:].mean(1)
        slope = start - end
        parts += [
            y[:, cut].mean(1),
            y[:, cut].std(1),
            spread[:, cut].mean(1),
            np.median(slope, 1),
            slope.std(1),
            np.mean(slope > 0, 1),
        ]
    # Medias por canal, manteniendo separado el halo.
    for j in [20, 26, 30, 34]:
        part = z[:, j : j + 4].mean(1)
        parts.extend([part[:, :, 0], part[:, :, -1], part[:, :, 1] - part[:, :, -1]])
    return np.column_stack(parts)


def paired(x, pos, p):
    mu = x.mean(0)
    scale = x.std(0).clip(1e-4)
    x = ((x - mu) / scale).clip(-3, 3)
    # Los contrastes intramano no aprenden una prevalencia. Se deja el intercepto
    # identificado por la parte supervisada que también incluye escenas no emparejadas.
    i, j = p[:, 0::2].ravel(), p[:, 1::2].ravel()
    assert pos[i].all() and not pos[j].any()
    a, b = p[:, :4].ravel(), p[:, 4:].ravel()
    s = np.column_stack([x, np.ones(len(x))])
    delta = s[i] - s[j]
    motion = s[b] - s[a]
    v = np.concatenate([s, delta, -delta])
    target = np.concatenate([pos, np.ones(len(i)), np.zeros(len(i))])
    ridge = 180 * np.eye(v.shape[1])
    ridge[-1, -1] = 1e-4
    ridge += 0.40 * (motion.T @ motion)
    w = np.zeros(v.shape[1])
    for _ in range(18):
        y = expit(v @ w)
        step = np.linalg.solve(
            (v.T * (y * (1 - y))) @ v + ridge, v.T @ (y - target) + ridge @ w
        )
        w -= step
        if np.linalg.norm(step) < 1e-6:
            break
    return dict(
        center=mu.tolist(), scale=scale.tolist(), coef=np.r_[w[-1], w[:-1]].tolist()
    )


def outputs(obs, model):
    x = features(obs)
    z = signals(obs)
    last = z[:, -4:].mean(1)
    center = np.median(last, 1)
    mad = 1.4826 * np.median(abs(last - center[:, None, :]), 1)
    # Medir la dispersión observada, sin dividir por la raíz del número de testigos.
    slope = np.median(z[:, -8:-4].mean(1) - last, 1)
    return np.column_stack(
        [apply(x, model["simple"]), apply(x, model["paired"]), center, mad, slope]
    )


def train():
    data = np.load(LAST / "train.npz")
    x = features(np.load(T / "train266.npy"))
    positive = np.isfinite(data["target"])
    model = dict(
        simple=logistic(x, positive, 180), paired=paired(x, positive, data["pairs"])
    )
    write(ROOT / "Cola266.json", model)
    results = {}
    for name in ("validation", "dev"):
        obs = np.load(T / (name + "266.npy"))
        q = outputs(obs, model)
        np.save(T / (name + "cola.npy"), q)
        d = np.load(LAST / (name + ".npz"))
        t = d["target"]
        p = d["pairs"]
        i, j = p[:, ::2].ravel(), p[:, 1::2].ravel()
        ceiling = 1 - labels(name)[j].min(1)
        hard = (ceiling >= 0.89) & (ceiling < 0.9)
        result = {}
        for k, s in [
            ("supervised", q[:, 0]),
            ("paired", q[:, 1]),
            ("simpleMargin", 0.1 - q[:, 2]),
            ("spreadMargin", 0.1 - q[:, 2] - q[:, 5]),
        ]:
            order = (s[i] > s[j]) + 0.5 * (s[i] == s[j])
            result[k] = dict(
                auc=float(roc_auc_score(np.isfinite(t), s)),
                order=float(order.mean()),
                orderHard=float(order[hard].mean()),
                nHard=int(hard.sum()),
                medianPositive=float(np.median(s[i])),
                medianControl=float(np.median(s[j])),
            )
            print(name, k, result[k], flush=True)
        results[name] = result
    write(ROOT / "Verificacion266.json", results)


if __name__ == "__main__":
    train()
