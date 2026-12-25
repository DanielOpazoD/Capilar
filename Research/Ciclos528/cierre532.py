"""Auditoría del final. Competencia entre decaimiento libre, rampa y parada."""

from functools import lru_cache
import numpy as np
from tejido529 import TIMES


@lru_cache(None)
def basis(n):
    t = TIMES[2:n]
    tau = np.linspace(0.23, 1.4, 118)[:, None]
    # La referencia temporal se fija en la retirada. Dos coeficientes lineales libres.
    dec = np.exp(-t / tau)
    caps = np.maximum(
        dec[None, :, :], np.exp(-np.linspace(1.65, 2.75, 14)[:, None, None])
    )
    return tau[:, 0], np.concatenate((dec, -t[None, :], caps.reshape(-1, len(t))))


def fit(y, n):
    tau, u = basis(n)
    h = y[2:n]
    uc = u - u.mean(1, keepdims=True)
    a = np.maximum(0, uc @ h / (uc * uc).sum(1).clip(1e-10))
    c = h.mean() - a * u.mean(1)
    s = ((c[:, None] + a[:, None] * u - h) ** 2).mean(1)
    k = np.argmin(s[: len(tau)])
    q = s[k] + 0.00065**2
    alt = min(s[len(tau) + 1 :]) + 0.00065**2
    near = np.where(s[: len(tau)] <= s[k] + 4 * q / max(len(h) - 2, 1))[0]
    return dict(
        tau=tau[k] * np.log(10),
        upper=tau[near[-1]] * np.log(10),
        sse=q**0.5,
        amplitude=a[k],
        base=c[k],
        ratio=alt / q,
        bic=len(h) * np.log((s[len(tau)] + 0.00065**2) / q),
        tail=np.polyfit(TIMES[n - 4 : n], y[n - 4 : n], 1)[0],
    )


def signals(a):
    v = np.log(a[:, :39].astype(float).reshape(-1, 13, 3).clip(6))
    z = v[:, :, 1] - v[:, :, 2]
    ref = np.median(z[:, 9:], 1)
    local = z[:, :9] - ref[:, None]
    return local, ref, v[:, :9].mean((1, 2))


def describe(a, r, p):
    used = np.flatnonzero(a[:, -1])
    if len(used) < 12 or not np.array_equal(used, np.arange(len(used))):
        return {}
    n = len(used)
    local, ref, lum = signals(a)
    y = np.median(local, 1)
    f = fit(y, n)
    short = fit(y, n - 2)
    net = p[:, n - 1]
    z = np.median(local[2:4], 0) - np.median(local[n - 3 : n], 0)
    peak = abs(np.diff(ref[2:n])).max()
    return dict(
        **f,
        n=n,
        diff=abs(short["tau"] - f["tau"]),
        track=np.median(a[2:n, 39]),
        minimum=np.min(a[2:n, 39]),
        drift=np.median(a[2:n, 40]),
        drop=np.median(z),
        agree=np.mean(z > 0.01),
        refjump=peak,
        flicker=np.percentile(abs(np.diff(lum[2:n], 2)), 85),
        sat=np.mean(a[2:n, :39] > 250),
        event=net[:, 0].mean(),
        hit=net[:, 1].mean(),
        level=net[:, 3].mean(),
        time=net[:, 2].mean(),
        sd=net[:, 2].std(),
        stable=abs(net[:, 2].mean() - p[:, n - 3, 2].mean()),
        left=TIMES[n - 1],
        truthfree=abs(f["tau"] - net[:, 2].mean()),
        strength=r["quality"],
    )
