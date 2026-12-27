"""Reloj corregido con pares de movimiento. Todos los descriptores se calculan en un solo video."""

import numpy as np
from rutas258 import T, ROOT, DEV, LAST
from datos259 import development
from reloj255 import neural


def region_features(raw, fixed, t):
    z = fixed
    b = z[:, :2].mean(1)
    end = z[:, -4:].mean(1)
    scale = np.sqrt(0.09 + b**2)
    noise = np.hypot(0.045, np.diff(z, axis=1).std(1))
    signal = z / scale[:, None]
    delta = (raw - fixed) / scale[:, None]
    diff = np.diff(signal, axis=1)
    margin = (0.10 * b - end) / noise

    def at(y, offset):
        u = ((t + offset - 0.50) * 4).clip(0, 37)
        lo = u.astype(int)
        r = np.arange(len(t))
        return y[r, lo] + (y[r, (lo + 1).clip(0, 37)] - y[r, lo]) * (u - lo)[:, None]

    features = [
        b,
        noise,
        margin,
        signal[:, -4:].mean(1),
        signal[:, -4:].std(1),
        signal[:, -8:-4].mean(1),
        diff.std(1),
        delta.mean(1),
        delta[:, -8:].std(1),
        delta[:, -8:].mean(1),
        delta[:, :2].mean(1),
    ]
    for dt in [-3, -2, -1, -0.5, 0, 0.5, 1, 2]:
        features.extend([at(signal, dt), at(delta, dt)])
    return np.column_stack(features)


def design(a, raw, fixed, z, prior, axis):
    t = a["t"]
    r0, r1 = [region_features(raw[:, :, j], fixed[:, :, j], t) for j in range(2)]
    clock = np.column_stack([z[:, :3], z[:, 12:16], prior[:, :3], a["post"]])
    dt = (clock - t[:, None]).clip(-1, 1)
    warp = np.tanh((t - 5) / 1.6)
    # Mantener separadas las desviaciones de señal y las discrepancias de tiempo.
    n = np.column_stack(
        [
            t,
            warp,
            dt,
            abs(dt),
            warp[:, None] * dt,
            z[:, 3:12],
            prior[:, 3:12],
            a["trust"],
            a["width"],
            a["ready"],
            a["sensitive"],
            a["rg"],
            a["optical"],
            a["green"],
        ]
    )
    # Predicción óptica separada, sin votos de las redes, con y sin corrección.
    projection = region_features(
        np.repeat(axis[:, :, :1], 3, axis=2), np.repeat(axis[:, :, 1:], 3, axis=2), t
    )[:, ::3]
    corrected = region_features(
        np.repeat(axis[:, :, 1:], 3, axis=2), np.repeat(axis[:, :, 1:], 3, axis=2), t
    )[:, ::3]
    return np.column_stack([r0, r1, n]), r0, r1, projection, corrected


def paired_fit(x, y, base, mask, pairs, penalty, weight):
    # Error robusto para recuperaciones visibles. La restricción entre brazos se aplica
    # solo a dos presentaciones de la misma recuperación con iluminación idéntica.
    mu = x[mask].mean(0)
    sd = x[mask].std(0).clip(0.002)
    h = ((x - mu) / sd).clip(-4, 4)
    h = np.column_stack([h, np.ones(len(x))])
    ix = pairs[:, [0, 2]].ravel()
    jx = pairs[:, [4, 6]].ravel()
    use = mask[ix] & mask[jx]
    ii, jj = ix[use], jx[use]
    np.testing.assert_allclose(y[ii], y[jj])
    changes = h[jj] - h[ii]
    yy = (base[ii] - base[jj]).clip(-1.2, 1.2)
    a = h[mask]
    b = (y[mask] - base[mask]).clip(-1.2, 1.2)
    coef = np.zeros(a.shape[1])
    ridge = np.eye(a.shape[1]) * penalty * len(a)
    ridge[-1, -1] = 0.01
    for _ in range(3):
        w = 1 / np.sqrt(1 + ((a @ coef - b) / 0.35) ** 2)
        lhs = a.T @ (w[:, None] * a) + weight * (changes.T @ changes)
        rhs = a.T @ (w * b) + weight * changes.T @ yy
        coef = np.linalg.solve(lhs + ridge, rhs)
    return mu, sd, coef


def transform(x, model):
    mu, sd, coef = model
    return (((x - mu) / sd).clip(-4, 4) @ coef[:-1] + coef[-1]).clip(-0.5, 0.5)


def fit(x, a, train, pairs):
    t, y = a["t"], a["target"]
    visible = (a["late"] > 0.45) & (t > 4.0) & np.isfinite(y)
    ok = train & visible
    reliable = ok & (a["avg"] > 0.55) & (a["prior"] > 0)
    definitions = [
        (x[0], ok, 0.70, 0),
        (x[0], ok, 0.70, 0.75),
        (x[0], reliable, 0.48, 0.50),
        (x[1], ok, 0.45, 1.0),
        (x[2], ok, 0.45, 1.0),
        (x[3], ok, 0.45, 1.0),
        (x[4], ok, 0.45, 1.0),
    ]
    return {
        f"{j}_{l}": v
        for j, (matrix, mask, alpha, w) in enumerate(definitions)
        for l, v in enumerate(paired_fit(matrix, y, t, mask, pairs, alpha, w))
    }


def corrections(x, m):
    return np.column_stack(
        [
            transform(matrix, [m[f"{j}_{k}"] for k in range(3)])
            for j, matrix in enumerate([x[0], x[0], x[0], *x[1:]])
        ]
    )


def load_data(pilot=False):
    a = development()
    if pilot:
        z = np.load(LAST / "gpu.npz")["z"]
    else:
        from inferir258 import detalle
        import torch

        torch.set_num_threads(1)
        z = neural(detalle(a["profile"]))
    prior = np.load(LAST / "gpu.npz")["z"]
    f = np.load(T / "dev259.npz")
    pairs = np.load(T / "dev.npz")["pairs"]
    return a, z, prior, f["raw"], f["fixed"], pairs


def train(pilot):
    a, z, prior, raw, fixed, pairs = load_data(pilot)
    x = design(a, raw, fixed, z, prior, np.load(T / "eje.npy"))
    cv = np.zeros((len(z), 7))
    for k in DEV:
        test = a["g"] == k
        m = fit(x, a, ~test, pairs)
        cv[test] = corrections([q[test] for q in x], m)
    if not pilot:
        np.savez(ROOT / "Reloj260.npz", **fit(x, a, np.ones(len(z), bool), pairs))
    np.savez(
        T / ("piloto.npz" if pilot else "fitted.npz"),
        cv=cv,
        z=z,
        regions=np.column_stack([x[1][:, 6:9], x[2][:, 6:9]]),
    )
    describe(a, cv, z, pairs)


def describe(a, cv, z, pairs):
    base, t = a["t"], a["target"]
    p = a["admitted"]
    allslow = (t >= 6) & (t < 8)
    rejected = ~p & (a["late"] > 0.8) & (a["prior"] > 2.0) & (a["avg"] > 0.8)
    i, j = pairs[:, [0, 2]].ravel(), pairs[:, [4, 6]].ravel()
    for k, v in [
        ("base", base),
        ("net", z[:, 1]),
        ("tree", base + a["tree"][:, 0]),
        *[(str(i), base + u) for i, u in enumerate(cv.T)],
    ]:
        out = []
        for mask in [p, rejected, allslow]:
            err = abs(v - t)[mask & allslow]
            out.append([int(sum(err < 0.5)), round(float(err.mean()), 4)])
        d = v[j] - v[i]
        print(k, out, round(float(d.mean()), 4), round(float(abs(d).mean()), 4))


if __name__ == "__main__":
    import sys

    train("--piloto" in sys.argv)
