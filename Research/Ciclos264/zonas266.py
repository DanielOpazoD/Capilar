"""Cuatro canales ópticos sin puntos compartidos. No se presupone independencia de sus errores."""

import numpy as np
from atlas80 import GRID
from rutas264 import T, LAST, ROOT, write
from reticula264 import raw, labels


def groups():
    radius = np.linalg.norm(GRID, axis=1)
    # Intercalar puntos de radio similar evita asignar toda la señal periférica
    # al mismo testigo. Cada zona cubre tejido central y periférico.
    angle = np.arctan2(GRID[:, 1], GRID[:, 0])
    sector = np.floor((angle + np.pi) * 8 / (2 * np.pi)).astype(int) % 8
    order = np.lexsort((radius, sector))
    links = [(145, 150), (140, 145), (135, 140), (127, 135)]
    return [(order[k::4], np.arange(l, r)) for k, (l, r) in enumerate(links)]


def field(a, idx):
    x = a[:, :, idx, :].astype("f")
    valid = (x[..., :3] > 2) & (x[..., :3] < 253)
    w = np.minimum(x[:, :1, :, 3:4], x[:, 1:, :, 3:4]).clip(0, 1)
    good = valid[:, :1] & valid[:, 1:]
    w = (0.15 + w) * good
    den = w.sum(2).clip(0.001)

    def mean(v):
        return (w * v).sum(2) / den

    before = x[:, :1, :, :3]
    changed = x[:, 1:, :, :3] - before
    signal = np.log(x[:, 1:, :, :3].clip(1) / before.clip(1))
    avg = mean(signal)
    rgb = mean(changed)
    spread = np.sqrt((mean(signal * signal) - avg * avg).clip(0))
    support = good.mean(2, dtype="f")
    return avg, rgb, mean(before), spread, support


def obs(a, idx, witness):
    t, r, baseline, sd, q = field(a, idx)
    b, v, control, ss, qq = field(a, witness)
    z = t - b
    y = r - v

    def chroma(x):
        return np.stack([x[..., 1] - x[..., 0], x[..., 1] - x[..., 2]], 2)

    gr = chroma(z)
    gr0 = chroma(t)
    # Magnitud de compresión y color inicial propios de cada canal.
    pre = t[:, :2].mean(1, keepdims=True)
    ref = b[:, :2].mean(1, keepdims=True)
    amp = np.hypot(0.045, chroma(pre - ref))
    scale = np.hypot(8, (y[:, :2]).mean(1, keepdims=True))
    features = [
        z,
        y,
        gr,
        gr0,
        t,
        b,
        v,
        chroma(y),
        sd,
        ss,
        q,
        qq,
        baseline,
        control,
        z * baseline,
        y / scale,
        gr / amp,
        np.tanh(z * 6),
        gr * np.tanh(12 * gr),
        z * ss,
        z * sd,
        z * q,
        z * qq,
        gr * np.tanh(10 * chroma(b)),
        z * np.tanh(4 * b),
        gr * np.tanh(5 * chroma(pre)),
        gr * np.tanh(5 * chroma(ref)),
    ]

    def expand(v):
        return np.broadcast_to(v, (len(v), 38, v.shape[-1]))

    return np.concatenate(features + [expand(pre), expand(ref)], 2).astype("f")


def design(a, k):
    if a.shape[1:] != (39, 150, 4) or not np.isfinite(a).all():
        raise ValueError("Retícula inválida")
    idx, w = groups()[k]
    return np.concatenate([obs(a[j : j + 128], idx, w) for j in range(0, len(a), 128)])


def normalize(x, mean, scale):
    return np.concatenate(
        [np.ones_like(x[:, :, :1]), ((x - mean) / scale).clip(-4, 4)], 2
    )


def fit(x, y, pairs):
    # El término de concordancia compara copias de una misma recuperación.
    # El término de contraste protege la diferencia con el control correspondiente.
    mu = x.mean((0, 1), dtype=float).astype("f")
    sd = x.std((0, 1), dtype=float).clip(0.0001).astype("f")
    scaled = normalize(x, mu, sd)
    n = scaled.shape[-1]
    base = np.eye(n) * 0.002 * len(x) * 38
    base[0, 0] = 1e-8
    vector = np.zeros(n)
    for u, v, factor in [
        (0, 2, 0.7),
        (0, 4, 0.7),
        (2, 6, 0.7),
        (4, 6, 0.7),
        (0, 1, 2.0),
        (2, 3, 2.0),
        (4, 5, 2.0),
        (6, 7, 2.0),
    ]:
        i, j = pairs[:, u], pairs[:, v]
        changes = (scaled[i] - scaled[j]).reshape(-1, n).astype(float)
        delta = (y[i] - y[j]).ravel().astype(float)
        base += factor * (changes.T @ changes)
        vector += factor * (changes.T @ delta)
    x = scaled.reshape(-1, n).astype(float)
    Y = y.ravel().astype(float)
    w = np.ones(len(x))
    for _ in range(3):
        xt = x.T * w
        coeff = np.linalg.solve(xt @ x + base, xt @ Y + vector)
        w = 1 / np.hypot(1, (x @ coeff - Y) / 0.08)
    return mu, sd, coeff


def outputs(d, m, k):
    mean, scale, c = [m[f"{k}_{i}"] for i in range(3)]
    # Guardar indicador de soporte. Las zonas saturadas no se interpretan como color normal.
    return np.stack([d[:, :, 6], d[:, :, 8], normalize(d, mean, scale) @ c], -1)


def predict(a, m):
    return np.stack([outputs(design(a, k), m, k) for k in range(4)], axis=2)


def describe(pred, y, p):
    # Medidas de cola en el reto de pares lentos. Se compara la misma escala para cada canal.
    z = pred[:, -8:, :, 2].mean(1)
    error = z - y[:, -8:].mean(1)[:, None]
    i, j = p[:, ::2].ravel(), p[:, 1::2].ravel()
    corr = np.corrcoef(error[p.ravel()].T)

    def rms(d):
        return np.sqrt(np.mean(d * d, 0)).tolist()

    signed = pred[:, -8:, :, 0:2].mean(1)
    out = {}
    for k, u in [
        ("relative", signed[:, :, 0]),
        ("raw", signed[:, :, 1]),
        ("estimated", z),
    ]:
        d = (u[j] - u[i]).mean(0)
        dist = rms(u[p[:, 4:].ravel()] - u[p[:, :4].ravel()])
        illumination = rms(
            u[p[:, [2, 3, 6, 7]].ravel()] - u[p[:, [0, 1, 4, 5]].ravel()]
        )
        out[k] = dict(
            motion=dist,
            light=illumination,
            separation=d.tolist(),
            order=((u[j] > u[i]) + 0.5 * (u[j] == u[i])).mean(0).tolist(),
            motionRatio=(dist / abs(d).clip(0.00001)).tolist(),
        )
    return dict(
        hands=len(p),
        correlation=corr.tolist(),
        mae=abs(error[p.ravel()]).mean(0).tolist(),
        avgMae=float(abs(error[p.ravel()].mean(1)).mean()),
        **out,
    )


def train():
    m = {}
    report = {}
    for name in ("train", "validation", "dev"):
        a = raw(name)
        y = labels(name)
        p = np.load(LAST / (name + ".npz"))["pairs"]
        results = []
        for k in range(4):
            d = design(a, k)
            if name == "train":
                for i, v in enumerate(fit(d, y, p)):
                    m[f"{k}_{i}"] = v
            results.append(outputs(d, m, k))
            print(name, k, flush=True)
        if name == "train":
            np.savez(ROOT / "Optica266.npz", **m)
        z = np.stack(results, 2)
        np.save(T / (name + "266.npy"), z)
        report[name] = describe(z, y, p)
        print("MAE", report[name]["mae"], report[name]["avgMae"], flush=True)
    write(ROOT / "Optica266.json", report)


if __name__ == "__main__":
    train()
