"""¿Aporta la zona opuesta información incremental en la cola? Control de halo y falange."""

import numpy as np
from rutas252 import T, ROOT, DEV, A, write


def channels(x):
    z = x[:, :, 14:66].reshape(len(x), 38, 13, 4).astype(float)

    def local(ks):
        w = 0.1 + z[:, :, ks, 3].clip(0, 1)
        return np.sum((z[:, :, ks, 1] - z[:, :, ks, 0]) * w, 2) / w.sum(2)

    # Centros opuestos en coordenadas del atlas. No se presupone independencia de códec.
    return (
        local([1, 5, 6, 12]),
        local([3, 8, 9, 10]),
        x[:, :, 1] - x[:, :, 0],
        x[:, :, 8] - x[:, :, 7],
    )


def score(a, b, groups):
    # Predicción a 0,25 s de los diez últimos valores. Solo ventanas anteriores.
    def lag(y, k):
        return y[:, 28 - k : 38 - k]

    shape = lag(b, 0).shape
    base = [np.broadcast_to(np.arange(10), shape)]
    for h in (1, 2, 4, 8):
        base.append(lag(b, h))
    for h in (2, 12, 28):
        base.append(np.broadcast_to(b[:, :h].mean(1, keepdims=True), shape))
    extra = [lag(a, 1), lag(a, 1) - lag(a, 2), lag(a, 1) - lag(a, 4)]
    target = lag(b, 0)
    losses = []
    for features in (base, base + extra):
        x = np.stack(features, axis=-1)
        err = np.zeros_like(target, dtype=float)
        for k in DEV:
            use = groups != k
            h = x[use].reshape(-1, x.shape[2])
            mu = h.mean(0)
            sd = h.std(0).clip(1e-5)

            def normalize(t):
                return np.column_stack([np.ones(len(t)), ((t - mu) / sd).clip(-6, 6)])

            p = normalize(h)
            coef = np.linalg.solve(
                p.T @ p + 0.002 * len(p) * np.eye(p.shape[1]), p.T @ target[use].ravel()
            )
            val = normalize(x[~use].reshape(-1, x.shape[2]))
            err[~use] = (val @ coef).reshape(-1, 10) - target[~use]
        losses.append((err**2).sum(1))
    return np.stack([*losses, ((target - target.mean()) ** 2).sum(1)], axis=-1)


def main():
    d = np.load(T / "dev.npz")
    x, g = d["x"], d["g"]
    seed = np.concatenate([np.load(A / f"celdas{k}.npz")["seed"] for k in DEV])
    a, b, c, e = channels(x)

    def symmetric(u, v):
        return score(u, v, g) + score(v, u, g)

    # Todos los perfiles registrados. No se emplean etiquetas ni resultados del lector.
    m = np.column_stack([symmetric(a, b), symmetric(c, e)])
    rng = np.random.default_rng(255)
    draws = 0

    def delta(z):
        return np.stack(
            [(z[..., i] - z[..., i + 1]) / z[..., i + 2] for i in [0, 3]], -1
        )

    campaigns = {}
    for k in DEV:
        h, j = np.unique(seed[g == k], return_inverse=True)
        per = np.zeros((len(h), 6))
        np.add.at(per, j, m[g == k])
        campaigns[k] = delta(per.sum(0)).tolist()
        draws += rng.exponential(size=(6000, 1)) * (
            rng.exponential(size=(6000, len(h))) @ per
        )
    ds = delta(draws)
    result = dict(
        n=len(g),
        hands=len(np.unique(seed)),
        byCampaign=campaigns,
        pooled=delta(m.sum(0)).tolist(),
        difference=float(-np.diff(delta(m.sum(0)))[0]),
        interval=np.quantile(ds[:, 0] - ds[:, 1], [0.025, 0.975]).tolist(),
    )
    write(ROOT / "Espacial255.json", result)
    print(result)


if __name__ == "__main__":
    main()
