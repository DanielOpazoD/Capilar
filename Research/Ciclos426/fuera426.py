"""Predicciones agrupadas por banco para evaluar el origen durante el desarrollo."""

import json

import numpy as np

from ancla426 import estimate, fit, historical, predict, variables
from datos426 import ZZ, Z


def main():
    tr, prev, t, tri, groups = historical()
    speed, features = variables(tr, prev)
    rows = []
    for path in [Z / "screen.jsonl", ZZ / "extra424.jsonl"]:
        with path.open() as f:
            for line in f:
                r = json.loads(line)
                rows.append((r[0] or 0, r[1]["valid"], r[3], r[5]))
    assert len(rows) == 4800
    x = np.load(ZZ / "screen.npy")
    primary = [r[3] for r in rows]
    s, h = variables(x, primary)
    scene = np.array([r[2] for r in rows])
    bank = np.arange(4800) // 960
    used = np.array([bool(valid) and y >= 5.8 for y, valid, *_ in rows]) & (bank < 4)
    np.testing.assert_allclose(h[used], features[groups == 3])
    np.testing.assert_allclose(s[used], speed[groups == 3])
    active = np.r_[np.full((groups != 3).sum(), -1), bank[used]]
    output = np.full(len(rows), np.nan)
    assert np.all(active[tri] == -1)
    for fold in range(5):
        mask = bank == fold
        assert not set(scene[mask]).intersection(scene[used & ~mask])
        keep = active != fold
        params = fit(speed[keep], features[keep], t[keep], tri)
        output[mask] = estimate(s[mask], h[mask], params)
    assert np.isfinite(output).all()
    np.testing.assert_allclose(
        output[bank == 4], predict(x[bank == 4], primary[3840:]), atol=1e-6
    )
    with (ZZ / "fixed-oof.tmp").open("wb") as f:
        np.save(f, output)
    (ZZ / "fixed-oof.tmp").replace(ZZ / "fixed-oof.npy")
    print(len(output), used.sum())


if __name__ == "__main__":
    main()
