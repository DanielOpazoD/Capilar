"""Descomposición espacial en dos regiones sin puntos compartidos y dos testigos comunes."""

import numpy as np
from rutas258 import ROOT, T, write


def chroma(z):
    return np.stack([z[..., 1] - z[..., 0], z[..., 2] - z[..., 0], z[..., 1]], -1)


def geometry(region):
    k = np.arange(4 if region == 0 else 8)
    phi = 2 * np.pi * k / len(k)
    return np.column_stack([np.cos(phi), np.sin(phi)])


def region(x, j):
    # Cinco zonas centrales (incluye primera corona) u ocho exteriores. El operador
    # no proporciona coordenadas. El atlas usa un sistema solidario al dedo.
    cells = slice(0, 5) if j == 0 else slice(5, 13)
    block = x[:, :, 14:66].reshape(len(x), 38, 13, 4)[:, :, cells]
    grad = x[:, :, 66:].reshape(len(x), 38, 13, 2)[:, :, cells]
    z = block[..., :3]
    q = block[..., 3].clip(0, 1)
    w = 0.1 + q
    w /= w.sum(2, keepdims=True)
    avg = (w[..., None] * z).sum(2)
    ref = x[:, :, 7:10]
    halo = x[:, :, :3]
    signal = chroma(avg - ref)
    residual = z - avg[:, :, None, :]
    # Solo anisotropía, gradientes, calidad y referencias para predecir la parte
    # afectada por el desplazamiento. Se excluye el color medio del pulpejo.
    coords = geometry(j)
    u = residual[:, :, 1:] if j == 0 else residual
    lateral = (u.swapaxes(-1, -2) @ coords) / len(coords)
    width = (w[..., None] * residual**2).sum(2) ** 0.5
    pos = q[:, :, 1:] if j == 0 else q
    g = np.concatenate(
        [
            lateral.reshape(len(x), 38, -1),
            width,
            grad.mean(2),
            grad.std(2),
            pos @ coords / len(coords),
            q.mean(2, keepdims=True),
            q.std(2, keepdims=True),
            ref,
            halo,
            x[:, :, 3:7],
            x[:, :, 10:14],
        ],
        2,
    )
    delta = np.diff(g, axis=1, prepend=g[:, :1])
    return signal.astype(float), np.concatenate([g, delta, np.abs(delta)], 2)


def edges(p):
    # 0/1 limpio, 2/3 luz, 4/5 movimiento, 6/7 ambos. Ninguna fila de test entra aquí.
    return p[:, :4].ravel(), p[:, 4:].ravel(), p[:, ::2].ravel(), p[:, 1::2].ravel()


def basis(x, mu, sd):
    z = ((x - mu) / sd).clip(-5, 5)
    return np.concatenate([z, np.tanh(1.5 * z), np.ones_like(z[:, :, :1])], -1)


def learn(x, p, j):
    x = x[p.ravel()]
    a, b, i, k = edges(np.arange(len(x)).reshape(-1, 8))
    s, g = region(x, j)
    mu = g[a].mean((0, 1))
    sd = g.std((0, 1)).clip(1e-5)
    h = basis(g, mu, sd)
    lhs = 0
    rhs = 0
    # Ajuste emparejado. La corrección debe cambiar al mover la MISMA mano,
    # ser baja si está quieta y preservar diferencias de perfusión verdadera.
    for v, t, w in [
        (h[b] - h[a], s[b] - s[a], 1.0),
        (h[a], np.zeros_like(s[a]), 0.35),
        (h[i] - h[k], np.zeros_like(s[i]), 1.5),
    ]:
        v = v.reshape(-1, v.shape[-1])
        lhs = lhs + w * v.T @ v
        rhs = rhs + w * v.T @ t.reshape(len(v), 3)
    coef = np.linalg.solve(lhs + len(a) * 38 * 0.045 * np.eye(len(lhs)), rhs)
    return {f"mu{j}": mu, f"sd{j}": sd, f"coef{j}": coef}


def project(x, m):
    raw = []
    fixed = []
    for j in (0, 1):
        s, g = region(x, j)
        base = basis(g, m[f"mu{j}"], m[f"sd{j}"])
        shift = base @ m[f"coef{j}"]
        raw.append(s)
        fixed.append(s - shift)
    return np.stack(raw, 2), np.stack(fixed, 2)


def reconstruct(x, m):
    if not len(x):
        raise ValueError("Sin perfiles")
    chunks = [project(x[i : i + 192], m) for i in range(0, len(x), 192)]
    return [np.concatenate(parts) for parts in zip(*chunks)]


def study(raw, fixed, pairs):
    a, b, i, k = edges(pairs)

    def compare(y):
        def rms(d):
            return np.sqrt((d**2).mean((0, 1))).tolist()

        return dict(
            motion=rms(y[b] - y[a]),
            motionLate=rms((y[b] - y[a])[:, -8:]),
            lateBias=(y[b] - y[a])[:, -8:].mean((0, 1)).tolist(),
            outcome=rms((y[i] - y[k])[:, -8:]),
            early=rms((y[i] - y[k])[:, :8]),
        )

    return dict(hands=len(pairs), observed=compare(raw), reconstructed=compare(fixed))


def train():
    d = np.load(T / "train.npz")
    m = {
        key: v for j in (0, 1) for key, v in learn(d["profile"], d["pairs"], j).items()
    }
    np.savez(ROOT / "Regiones259.npz", **m)
    out = {}
    for k in ("train", "validation", "dev"):
        rows = np.load(T / (k + ".npz"))
        raw, fixed = reconstruct(rows["profile"], m)
        np.savez(T / (k + "259.npz"), raw=raw, fixed=fixed)
        out[k] = study(raw, fixed, rows["pairs"])
        z = out[k]
        print(
            k,
            [
                (
                    j,
                    np.round(v["motionLate"], 3).tolist(),
                    np.round(v["outcome"], 3).tolist(),
                )
                for j, v in z.items()
                if j != "hands"
            ],
            flush=True,
        )
    write(ROOT / "Regiones259.json", out)


if __name__ == "__main__":
    train()
