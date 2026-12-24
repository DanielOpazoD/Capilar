"""Desarrollo histórico del especialista. Usar solo tras preparar historico426.py."""

import json

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata

from especialista429 import FILE, HERE, basis, decide, features, score

BANKS = (400, 406, 412, 418, 424)


def history():
    from politica424 import decide as previous

    from historico426 import ZZ, Z

    for path in (Z / "screen.jsonl", ZZ / "extra424.jsonl"):
        with path.open() as f:
            for line in f:
                t, m, _start, seed, w, prev, q, rival, loss, new, shared = json.loads(
                    line
                )
                a = new["conjunto"]
                prior = {"prev418": w["final"]}
                prior["prev424"] = previous(prior, m, prev, q, a, rival, loss, shared)[
                    0
                ]
                yield (seed, t or 0, prior, m, prev, q, a, rival, loss, shared)


def fit(x, y):
    location = x.mean(0)
    scale = x.std(0).clip(1e-3)
    z = np.c_[np.ones(len(y)), basis(x, location, scale)]

    def objective(w):
        d = z @ w
        e = expit(d) - y
        # Penalización L2 de pendientes. El origen no se penaliza.
        return np.logaddexp(0, d).sum() - d @ y + 12.5 * (
            w[1:] @ w[1:]
        ), z.T @ e + 25 * np.r_[0, w[1:]]

    res = minimize(objective, np.zeros(z.shape[1]), jac=True, method="L-BFGS-B")
    assert res.success and np.isfinite(res.x).all()
    return location, scale, res.x


def measure(rows, p):
    totals = []
    for (_, t, prior, m, _, q, a, _, _, shared), pred in zip(rows, p, strict=True):
        s = (
            decide(prior, m, q, a, shared, pred)
            if m["valid"]
            else {"veto": True, "rescue": False, "extra": False}
        )
        before = prior["prev424"]
        after = None if s["veto"] else before
        if s.get("time") is not None:
            after = {"side": -1, "t": s["time"]}

        def stats(d, t=t):
            num = d and d["side"] == -1
            e = abs(d["t"] - t) if num else 0.0
            return [
                int(bool(d) and not t),
                int(bool(num and t >= 8)),
                int(bool(d and d["side"] == 1 and t >= 8)),
                *[
                    x
                    for selected in (0 < t < 6, 6 <= t < 8)
                    for x in (
                        int(bool(num and selected)),
                        int(bool(num and selected and e < 0.5)),
                        e if num and selected else 0.0,
                    )
                ],
            ]

        b, c = stats(before), stats(after)
        totals.append(
            [
                *b,
                *c,
                int(c[0] > b[0]),
                int(c[1] > b[1]),
                int(s["rescue"]),
                int(s["extra"]),
                int(bool(s["veto"] and before)),
            ]
        )
    sums = np.asarray(totals).sum(0)
    out = {}
    for k, offset in (("prev424", 0), ("expert", 9)):
        d = sums[offset : offset + 9]
        out[k] = {"fp": int(d[0]), "under": int(d[1]), "prolonged": int(d[2])}
        for group, i in (("fast", 3), ("slow", 6)):
            out[k][group] = {
                "n": int(d[i]),
                "hit": int(d[i + 1]),
                "mae": float(d[i + 2] / d[i]) if d[i] else None,
            }
    out.update(
        zip(
            ("newFP", "newUnder", "rescue", "extra", "veto"),
            map(int, sums[18:]),
            strict=True,
        )
    )
    return out


def main():
    rows = list(history())
    assert len(rows) == 4800
    x = np.stack([features(*r[3:]) for r in rows])
    y = np.array([float(r[1] > 0) for r in rows])
    valid = np.array([bool(r[3]["valid"]) for r in rows])
    b = np.repeat(BANKS, 960)
    seeds = np.array([r[0] for r in rows])
    oof = np.zeros(len(rows))
    for k in BANKS:
        train = valid & (b != k)
        test = valid & (b == k)
        assert not set(seeds[train]) & set(seeds[test])
        oof[test] = score(x[test], fit(x[train], y[train]))
    params = fit(x[valid], y[valid])
    FILE.write_text(
        json.dumps(
            dict(
                zip(
                    ("location", "scale", "coef"),
                    [v.tolist() for v in params],
                    strict=True,
                )
            ),
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )
    p = score(x, params)
    positives = y[valid].sum()
    auc = (rankdata(oof[valid]) @ y[valid] - positives * (positives + 1) / 2) / (
        positives * (valid.sum() - positives)
    )
    d = {
        "valid": int(valid.sum()),
        "aucOOF": float(auc),
        "brierOOF": float(np.mean((oof[valid] - y[valid]) ** 2)),
        "oof": measure(rows, oof),
        "fitted": measure(rows, p),
        "oofByBank": {
            k: measure(rows[i * 960 : i * 960 + 960], oof[i * 960 : i * 960 + 960])
            for i, k in enumerate(BANKS)
        },
    }
    (HERE / "Especialista429.json").write_text(
        json.dumps(d, indent=2, allow_nan=False) + "\n"
    )
    print(d["oof"], d["fitted"])


if __name__ == "__main__":
    main()
