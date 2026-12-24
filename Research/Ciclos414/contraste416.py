"""Aprender evidencia adicional de cruce y error del reloj sin usar metadatos del caso."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

FILE = Path(__file__).with_name("Contraste416.json")


def signals(m, prev, q, a, rival, loss):
    # Comparar los dos relojes sin usar el tiempo simulado ni la clase de video.
    vals = [
        rival,
        q["info"],
        loss,
        q["postVote"],
        q["progress"],
        q["central"] - q["outer"],
        q["support"],
    ]
    vals.extend(
        m[k]
        for k in (
            "tail",
            "late",
            "snr",
            "speed",
            "coherence",
            "lateRange",
            "disagreement",
            "slope",
            "step",
            "drift",
            "amplitude",
        )
    )
    for z in (prev, a):
        vals.extend(
            z[k]
            for k in (
                "event",
                "Pshort",
                "Plong",
                "min",
                "near",
                "median",
                "before",
                "spread",
                "double",
                "p8",
                "d8",
                "end",
                "at8",
                "ended",
                "sd",
            )
        )
    vals.extend(
        [
            a["median"] - prev["median"],
            abs(a["median"] - prev["median"]),
            a["speed"],
            a["slopeEnd"],
            a["gapEnd"],
            a["gapSD"],
            a["gap8"],
            a["gap8"] - a["gapEnd"],
        ]
    )
    return np.asarray(vals, dtype=float)


def design(x, mean, sd):
    z = ((x - mean) / sd).clip(-3.5, 3.5)
    return np.concatenate((z, abs(z)), axis=-1)


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -32, 32)))


def fit(features, t, clock):
    mean = features.mean(0)
    scale = features.std(0).clip(0.001)
    z = design(features, mean, scale)

    def solve(select, y, binary):
        u = np.c_[np.ones(select.sum()), z[select]]
        y = y[select]
        coef = np.zeros(u.shape[1])
        lam = np.eye(len(coef)) * len(y) * (0.012 if binary else 0.20)
        lam[0, 0] = 0
        for _ in range(16):
            f = u @ coef
            if binary:
                p = sig(f)
                d = p - y
                weights = p * (1 - p)
            else:
                # Mínimos cuadrados reponderados para evitar que decidan los errores extremos.
                weights = 0.4 / np.maximum(0.4, abs(f - y))
                d = weights * (f - y)
            coef -= np.linalg.solve((u.T * weights) @ u + lam, u.T @ d + lam @ coef)
        return coef.tolist()

    return {
        "mean": mean.tolist(),
        "scale": scale.tolist(),
        "coef": [
            solve(t >= 0, t > 0, True),
            solve(t > 0, t >= 8, True),
            solve(t > 0, t - clock, False),
        ],
    }


def apply(x, p):
    z = design(x, p["mean"], p["scale"])
    weights = np.asarray(p["coef"])
    v = z @ weights[:, 1:].T + weights[:, 0]
    v[..., :2] = sig(v[..., :2])
    return v


@lru_cache
def load():
    return json.loads(FILE.read_text())["fit"]


def assess(m, prev, q, a, rival, loss):
    return apply(signals(m, prev, q, a, rival, loss), load()).tolist()


def run():
    from datos414 import Y

    obs = []
    for i, line in enumerate((Y / "screen.jsonl").open()):
        t, m, _start, seed, prior, prev, q, rival, loss, new = json.loads(line)
        if not m["valid"]:
            continue
        a = new["conjunto"]
        obs.append(
            (
                i,
                seed,
                t or 0,
                a["median"],
                signals(m, prev, q, a, rival, loss),
                a["event"],
                a["p8"],
                a["before"],
                bool(prior["final"]),
            )
        )
    idx, seed, t, c, x, event, p8, before, old = map(np.asarray, zip(*obs, strict=True))
    assert np.isfinite(x).all()
    out = np.zeros((2880, 3))
    report = {}
    for j, k in enumerate(["400", "406", "412"]):
        take = idx // 960 == j
        assert not set(seed[take]) & set(seed[~take])
        p = fit(x[~take], t[~take], c[~take])
        prob, side, err = apply(x, p).T
        out[idx[take]] = np.c_[prob, side, err][take]
        slow = take & (t >= 6) & (t < 8)

        def mae(mask, err=err):
            return [
                float(abs((v - t)[mask]).mean()) if mask.any() else None
                for v in (before, c, c + err)
            ]

        report[k] = {
            "n": int(take.sum()),
            "mae": mae(slow),
            "common": mae(slow & old),
            "crossBrier": [
                float(((v - (t > 0)) ** 2)[take].mean()) for v in (event, prob)
            ],
            "sideBrier": [
                float(((v - (t >= 8)) ** 2)[take & (t > 0)].mean()) for v in (p8, side)
            ],
        }
        print(k, report[k])
    np.save(Y / "oof.npy", out)
    FILE.write_text(
        json.dumps({"heldOut": report, "fit": fit(x, t, c)}, indent=2, allow_nan=False)
        + "\n"
    )


if __name__ == "__main__":
    run()
