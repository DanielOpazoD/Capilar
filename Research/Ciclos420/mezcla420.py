"""Reloj absoluto de una sola toma. Ajuste en bancos previos y comparación omitiendo un banco entero."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

FILE = Path(__file__).with_name("Mezcla420.json")


def inputs(m, prev, a, q, prior):
    # Todas las propuestas se expresan en segundos desde el movimiento inicial.
    t0 = (prior or {}).get("t")
    times = [
        a["anchored"],
        a["median"],
        a["before"],
        prev["median"],
        prev["before"],
        m["t"],
        t0 or prev["before"],
    ]
    signs = [
        a["p8"],
        prev["p8"],
        a["double"],
        a["spread"],
        a["anchorSD"],
        a["event"],
        a["gap8"],
        a["gapEnd"],
        q["info"],
        m["quality"],
        m["speed"],
        m["bend"],
        float(t0 is not None),
    ]
    return np.array(times), np.array(signs + [a["median"] - v for v in times])


def design(x, mean, scale):
    z = np.clip((x - mean) / scale, -3, 3)
    return np.concatenate([np.ones_like(z[..., :1]), z], -1)


def predict(z, w, t):
    h = z @ w
    p = np.exp(h - h.max(-1, keepdims=True))
    p /= p.sum(-1, keepdims=True)
    return np.sum(p * t, axis=-1), p


def fit(x, t, y):
    from scipy.optimize import minimize

    mean = x.mean(0)
    scale = x.std(0).clip(0.04)
    u = design(x, mean, scale)
    w0 = np.zeros((u.shape[1], t.shape[1]))

    def loss(flat):
        w = flat.reshape(w0.shape)
        value, p = predict(u, w, t)
        e = value - y
        smooth = np.hypot(0.25, e)
        # Regularización de las pendientes, con menor penalización al intercepto.
        reg = 0.035 * w
        reg[0] *= 0.15
        derivative = p * (t - value[:, None])
        return smooth.mean() + 0.5 * np.sum(w * reg), (
            (u.T @ (derivative * (e / smooth)[:, None])) / len(x) + reg
        ).ravel()

    opt = minimize(loss, w0.ravel(), method="L-BFGS-B", jac=True)
    assert opt.success and np.isfinite(opt.x).all()
    return {
        "mean": mean.tolist(),
        "scale": scale.tolist(),
        "w": opt.x.reshape(w0.shape).tolist(),
    }


def apply(params, x, t):
    return predict(
        design(x, params["mean"], params["scale"]), np.array(params["w"]), t
    )[0]


@lru_cache
def load():
    return json.loads(FILE.read_text())["fit"]


def infer(m, prev, a, q, prior):
    t, x = inputs(m, prev, a, q, prior)
    return float(apply(load(), x, t))


def run():
    from datos420 import Z

    rows = []
    for i, line in enumerate((Z / "screen.jsonl").open()):
        y, m, _, seed, r, prev, q, _, _, new, _ = json.loads(line)
        if not m["valid"] or not y:
            continue
        t, x = inputs(m, prev, new["conjunto"], q, r["final"])
        rows.append([i, seed, t, x, y, bool((r["final"] or {}).get("t"))])
    idx, seed, t, x, y, prior = map(np.array, zip(*rows, strict=True))
    assert np.isfinite(x).all() and np.isfinite(t).all()
    out = np.zeros(len(t))
    for i in range(4):
        test = idx // 960 == i
        assert not set(seed[test]) & set(seed[~test])
        out[test] = apply(fit(x[~test], t[~test], y[~test]), x[test], t[test])
    report = {}
    for i, name in enumerate(["400", "406", "412", "418"]):
        report[name] = {}
        for mode, subset in [
            ("all", y > 0),
            ("slow", (y >= 6) & (y < 8)),
            ("spoken", (y >= 6) & (y < 8) & prior),
            ("late", y >= 8),
        ]:
            mask = (idx // 960 == i) & subset
            d = {}
            for key, values in [
                ("418", t[:, 6]),
                ("anchor", t[:, 0]),
                ("median", t[:, 1]),
                ("blend", out),
            ]:
                e = values[mask] - y[mask]
                d[key] = {
                    "n": len(e),
                    "mae": float(abs(e).mean()),
                    "bias": float(e.mean()),
                    "hits": int((abs(e) < 0.5).sum()),
                }
            report[name][mode] = d
            print(
                name, mode, [(k, round(a["mae"], 3), a["hits"]) for k, a in d.items()]
            )
    a = np.full(3840, np.nan)
    a[idx] = out
    np.save(Z / "oof.npy", a)
    FILE.write_text(
        json.dumps({"fit": fit(x, t, y), "heldOut": report}, allow_nan=False, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    run()
