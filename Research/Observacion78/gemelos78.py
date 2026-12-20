"""Synthetic optical signals only. Independent of previous image renderer and test videos."""

import numpy as np
from rasgos77 import GRID

N = 3000
SEED = 78033091


def generate(rng, n):
    # One family shares the very same surface, motion, noise and light.
    def u(a, b):
        return rng.uniform(a, b, (n, 1, 1, 1))

    def noise(*dims):
        return rng.normal(size=(n, *dims))

    band = rng.integers(0, 4, (n, 1, 1, 1))
    lo = np.array([1.25, 3.0, 6.0, 8.0])[band]
    hi = np.array([3.0, 6.0, 8.0, 9.5])[band]
    T = lo + (hi - lo) * u(0, 1)
    time = GRID[None, :, None, None]
    strength = u(7, 29)
    limit = u(0.1001, 0.15)
    shape = u(0.77, 2.4)
    # A normalized time warp with an optional slow phase, still crossing at T.
    ratio = time / T
    warp = ratio + u(-0.72, 0.72) * np.sin(np.pi * np.minimum(ratio, 1)) / np.pi
    floor = u(0, 0.08)
    d = floor + (1 - floor) * np.exp(np.log((0.1 - floor) / (1 - floor)) * warp**shape)
    assert np.all((time < T) == (d > 0.10))
    stall = np.maximum(d, limit)
    active = np.exp(-np.log(10) * (time / u(10.5, 14.5)) ** shape)
    # Zone variability has zero spatial mean at each time and cannot move global T90.
    a = noise(1, 13, 1)
    a = (a - a.mean(2, keepdims=True)) / np.maximum(
        np.max(abs(a - a.mean(2, keepdims=True)), axis=2, keepdims=True), 1
    )
    hue = np.concatenate([u(-0.03, 0.28), np.ones_like(strength), u(0.50, 0.98)], -1)
    amp = strength * hue
    albedo = np.array([175, 117, 92]) + u(-44, 34) + noise(1, 13, 3) * 4
    ramp = time / 10
    drift = noise(1, 1, 3) * 2.0 * ramp + noise(38, 1, 1) * 0.35
    flare = np.exp(-(((time - u(2, 9)) / u(0.4, 2.8)) ** 2)) * u(0, 20)
    radius = np.where(np.arange(13)[None, None, :, None] < 5, 1.0, 0.52)
    core = drift + flare * radius + noise(38, 13, 3) * u(0.3, 1.5)
    ring = drift + 0.48 * flare + noise(38, 13, 3) * 0.8
    shaft = np.broadcast_to(drift + noise(38, 1, 3) * 0.42, core.shape)
    jitter = noise(38, 13, 3) * 0.6
    q = np.broadcast_to(u(0.08, 0.6), core[..., :1].shape)
    carry = np.broadcast_to(albedo, core.shape)

    def tissue(y):
        return amp * (y + 0.62 * a * y * (1 - y))

    def encode(signal):
        c = core + signal
        r = ring + 0.31 * signal
        raw = c + jitter
        rel = 240 * np.log((albedo + 14 + c).clip(1) / (albedo + 14 + shaft).clip(1))
        x = np.zeros((n, 38, 13, 24), dtype="f")
        x[..., :16] = np.concatenate((c, r, shaft, raw, carry, q), -1)
        x[..., 18:20] = rel[..., 1:] - rel[..., :1]
        return x.astype("e")

    # Inversion of the differential color by an optical artifact with partial spatial coherence.
    local = (d - stall) * amp * radius * u(0.5, 1.4)
    x = encode(tissue(d))
    y = encode(tissue(stall))
    z = encode(tissue(stall) + local)
    w = encode(tissue(active))
    # Perfect imitation. This upper bound deliberately cancels every observed difference.
    twins = encode(tissue(stall) + (tissue(d) - tissue(stall)))
    assert np.array_equal(x, twins)
    shared = (d >= limit).reshape(n, 38)
    assert np.array_equal(x[shared], y[shared]) and np.array_equal(x[shared], z[shared])
    return (
        np.stack([x, y, z, w], 1),
        T.ravel(),
        limit.ravel(),
        strength.ravel(),
        shared.sum(1),
    )


if __name__ == "__main__":
    x, *a = generate(np.random.default_rng(123), 120)
    print(x.shape, np.isfinite(x).all())
