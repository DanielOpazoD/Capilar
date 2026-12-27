"""Curvas y diferencias espaciales. El tiempo y área representados nunca dependen de la variable objetivo."""

import numpy as np
from huella545 import FIXED, support
from malla545 import UV

NAMES = [*FIXED, "huella", "gradiente", "permutada"]
RHO = np.linalg.norm(UV, axis=1)
BANDS = np.digitize(RHO, [0.38, 0.68])


def arrival(y, t):
    """Mitad del cambio observado. Sin normalizar señales casi constantes."""
    floor = float(np.mean(y[:3]))
    change = float(np.mean(y[-3:]) - floor)
    if change < 0.012:
        return np.nan
    v = y >= floor + change * 0.5
    hits = np.flatnonzero(v[:-1] & v[1:])
    if len(hits) == 0:
        return np.nan
    k = int(hits[0])
    if k == 0:
        return float(t[0])
    p = np.clip((floor + change * 0.5 - y[k - 1]) / max(y[k] - y[k - 1], 1e-8), 0, 1)
    return float(t[k - 1] + p * (t[k] - t[k - 1]))


def radial(changes, t, w, labels=BANDS):
    out = []
    for k in range(3):
        q = w * (labels == k)
        out.append(arrival(changes @ (q / q.sum()), t) if q.sum() >= 2 else np.nan)
    return np.array(out)


def photometry(x, raw):
    # Alinear el mismo soporte a partir del fotograma de referencia.
    k = np.flatnonzero(x[: len(raw), 140] >= 0.5999)
    if len(k) < 10:
        return None
    t = x[k, 140]
    if (np.diff(t) > 0.085).any():
        return None
    rgb = raw[k, :, :3]
    valid = raw[k, :, 3]
    ref = x[k, 75:99].reshape(-1, 8, 3)

    def ch(a):
        z = np.log(a.clip(8))
        return np.stack(
            [z[:, :, 2] - z[:, :, 1], z[:, :, 1] - z[:, :, 0], z.mean(2)], 2
        )

    # Pesos estables incluso cuando cambia el brillo.
    w = np.where(valid.min(0) >= 0.35, valid.mean(0), 0.0)
    rf = ch(ref)
    q = x[k, 124:132].min(0)
    if (q > 0.35).sum() < 2:
        return None
    shaft = np.median(rf[:, q > 0.35], 1)
    delta = ch(rgb) - shaft[:, None, :]
    return t, delta - delta[:3].mean(0, keepdims=True), w, shaft - shaft[:3].mean(0)


def summarize(y, t):
    # Ocho soportes de tiempo relativos, sin prolongar artificialmente las curvas.
    yy = np.stack([v.mean(0) for v in np.array_split(y, 8)])
    diff = np.diff(yy, axis=0)
    return np.concatenate(
        [
            yy[1:].ravel(),
            diff[:3].mean(0),
            diff[-2:].mean(0),
            np.std(diff, axis=0),
            np.std(np.diff(y, axis=0), axis=0),
        ]
    )


def spatial(y, t, w, uv):
    rho = np.linalg.norm(uv, axis=1)
    labels = np.digitize(rho, [0.38, 0.68])
    times = radial(y[:, :, 0], t, w, labels)
    vals = []
    # Cada par usa el mismo canal y referencia. Si falta soporte no se inventa una curva.
    for u, v in [
        (labels == 0, labels == 2),
        (uv[:, 0] < -0.14, uv[:, 0] > 0.14),
        (uv[:, 1] < -0.14, uv[:, 1] > 0.14),
    ]:
        a = w * u
        b = w * v
        good = min(a.sum(), b.sum()) >= 2
        if good:
            z = y[:, :, 0] @ (a / a.sum() - b / b.sum())
            vals.extend([1, *[i.mean() for i in np.array_split(z, 5)], z.std()])
        else:
            vals.extend([0] * 7)
    ok = np.isfinite(times)
    lag = times[2] - times[0] if ok[0] and ok[2] else 0
    return np.r_[vals, ok, np.nan_to_num(times), lag]


def profiles(x, raw, probs, shuffle):
    p = photometry(x, raw)
    result = {}
    a = {}
    for name in [*FIXED, "huella"]:
        w = support(name, probs)
        u = w * p[2] if p is not None else w * 0
        enough = (u > 0).sum() >= max(1, int(np.ceil(0.4 * (w > 0).sum())))
        if name == "huella":
            enough = bool(enough and (u > 0).sum() >= 12)
        if enough:
            t, y, _, ref = p
            z = np.einsum("trc,r->tc", y, u / u.sum())
            decay = z[-3:].mean(0) - z[:3].mean(0)
            feat = np.r_[t[-1], summarize(z, t), ref[-3:].mean(0), ref.std(0)]
            a[name] = float(decay[0])
        else:
            feat = np.zeros(40)
            a[name] = np.nan
        assert len(feat) == 40
        result[name] = (feat, bool(enough))
        if name == "huella":
            for key, uv in [("gradiente", UV), ("permutada", UV[shuffle])]:
                aux = spatial(y, t, u, uv) if enough else np.zeros(28)
                result[key] = (np.r_[feat, aux], bool(enough))
    return result, a


def experiment():
    # Mismo número de celdas y curvas con/sin orden radial.
    rng = np.random.default_rng(5455)
    t = np.arange(18, 67) / 30
    w = np.ones(len(UV))
    data = {}
    for name, delay in [
        ("sin_cambio", 0.0),
        ("uniforme", 0.0),
        ("hacia_fuera", 0.5),
        ("hacia_dentro", -0.5),
    ]:
        true = []
        shuffled = []
        for _ in range(256):
            mid = 1.25 + delay * (RHO - 0.6)
            base = (
                0.12 / (1 + np.exp(-(t[:, None] - mid) / 0.1))
                if name != "sin_cambio"
                else 0.0
            )
            z = base + rng.normal(0, 0.003, (len(t), len(w)))
            times = radial(z, t, w)
            perm = radial(z[:, rng.permutation(len(w))], t, w)
            true.append(times[2] - times[0])
            shuffled.append(perm[2] - perm[0])

        def stats(a):
            u = np.array(a)
            u = u[np.isfinite(u)]
            return dict(
                n=len(u),
                quantiles=np.percentile(u, [2.5, 50, 97.5]).tolist()
                if len(u)
                else None,
            )

        data[name] = dict(original=stats(true), permuted=stats(shuffled))
    return data


if __name__ == "__main__":
    import json

    print(json.dumps(experiment(), indent=1))
