"""Robust interpolation of censored red signals, evaluated without T90 regression labels."""

import json
import numpy as np
import torch
from saturacion78 import attenuate, summary
from rasgos77 import describe, aligned, records, HOME
from inferir77 import load, predict
from inferir78 import HERE, device


def features(x):
    def lag(u):
        return np.concatenate([u[:, :1], u[:, :-1]], 1)

    # No central red or log chromaticity is visible to the regression.
    u = x[..., 1:3]
    raw = x[..., 10:12]
    ref = (x[..., 13:15] - 110) / 55
    ring = x[..., 3:6]
    shaft = x[..., 6:9]
    ext = u - shaft[..., 1:]
    return np.concatenate(
        [
            np.ones_like(u[..., :1]),
            u,
            raw,
            ring,
            shaft,
            ref,
            ext * ref,
            u - lag(u),
            ring - lag(ring),
            ext - ext.mean(2, keepdims=True),
            u - x[:, :3, ..., 1:3].mean(1, keepdims=True),
            ext * np.abs(ext) / 25,
        ],
        -1,
    )


def fit():
    rng = np.random.default_rng(78002)
    with np.load(HOME.parent / "r76" / "banco74.npz") as d:
        x = d["entrena_x"]
        valid = d["entrena_label"][:, 0] > 0
    idx = rng.choice(np.flatnonzero(valid), 1000, replace=False)
    design = []
    response = []
    for sub in np.array_split(idx, 20):
        z = x[sub].astype("f")
        a = features(z)
        design.append(a.reshape(-1, a.shape[-1])[::3])
        response.append(z[..., [0, 9]].reshape(-1, 2)[::3])
    a = np.vstack(design).astype(float)
    y = np.vstack(response).astype(float)
    w = np.ones((len(a), 1))
    for _ in range(5):
        b = np.linalg.solve(a.T @ (w * a) + 20 * np.eye(a.shape[1]), a.T @ (w * y))
        w = np.minimum(1, 3 / (np.abs(y - a @ b).mean(1, keepdims=True) + 1.0e-6))
    return b


def repair(x, b):
    z = x.astype("f")
    ref = z[..., 12]
    u = ref + z[..., 0]
    mask = (ref >= 254.5) | (u >= 254.5)
    before = np.log((u + 14) / (ref + 14))
    proxy = features(z) @ b
    for j, k in enumerate([0, 9]):
        m = mask | ((ref + z[..., k]) >= 254.5)
        z[..., k] = np.where(m, proxy[..., j].clip(-55, 55), z[..., k])
    # Working red basal only to reconstruct the log ratio, never a claim of observed color.
    den = np.where(ref >= 254.5, (z[..., 13] + 60).clip(95, 240), ref)
    after = np.log((den + z[..., 0] + 14) / (den + 14))
    z[..., 18:20] += 240 * (before - after)[..., None]
    return z


def main():
    torch.set_num_threads(1)
    b = fit()
    np.save(HERE / "rojo.npy", b)
    nets = load(device())
    report = {}
    for g in ("ciega77", "replica77"):
        x = np.load(HOME / "datos" / (g + ".npy"))
        rows = aligned(records(g))
        y = np.array(
            [r["T"] + r["start"] - r["q"]["start"] if r["T"] else -1 for r in rows]
        )
        base = describe(predict(nets, x).mean(1))
        out = {}
        for gain in (1.0, 1.25, 1.5):
            perturbed, clip = attenuate(x, gain)
            for method, v in [("sin", perturbed), ("con", repair(perturbed, b))]:
                estimates = describe(predict(nets, v).mean(1))
                out[str(gain) + method] = summary(estimates, base, y, clip)
                print(
                    g,
                    gain,
                    method,
                    out[str(gain) + method]["timeMove50"],
                    out[str(gain) + method]["mae"],
                    flush=True,
                )
        report[g] = out
    (HERE / "Rojo.json").write_text(json.dumps(report, indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
