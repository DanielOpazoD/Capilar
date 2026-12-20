"""Detector terminal sin fecha propuesta ni decisión de otro lector como entrada."""

from evidencia108 import sigmoid
import numpy as np
from r117.riesgo import fit, predict


def optical(u):
    d = u["deficit"]
    c = u["rgb"].reshape(len(d), 38, 13, 3)
    width = u["scale"].reshape(c.shape)
    end = c[:, -4:].mean(1)
    delta = end - c[:, -8:-4].mean(1)
    centered = c - c.mean(2, keepdims=True)
    change = centered[:, -4:].mean(1) - centered[:, -8:-4].mean(1)
    # Tres familias de resúmenes espaciales. No se localiza el cruce.
    fields = [
        u["mass"],
        u["vote"],
        u["logit"],
        u["odds"],
        u["crossStd"],
        u["voteStd"],
        d[:, 0],
        d[:, -4:].mean(1),
        d[:, -1],
        d[:, -8:-4].mean(1) - d[:, -4:].mean(1),
        u["dspread"][:, -4:].mean(1),
        width[:, -4:].mean((1, 2)),
        end.mean(1),
        end.std(1),
        delta.mean(1),
        abs(change).mean(1),
        delta.std(1),
        c[:, :2].mean((1, 2)),
        c[:, :2].std(2).mean(1),
        abs(centered[:, -4:]).mean((1, 2)),
        abs(centered[:, -4:] - centered[:, -5:-1]).mean((1, 2)),
        np.abs(end[:, :5].mean(1) - end[:, 5:].mean(1)),
    ]
    if "exists" in u:
        fields.extend(
            [u["exists"], u["kinetics"][:, -4:].mean(1), u["kinStd"][:, -4:].mean(1)]
        )
    return np.column_stack(fields)


def observe(p, u, w=None):
    counters = [
        p[f"n{j}_{s}"]
        for j in (110, 111, 116)
        for s in ["safe", "support", "vote", "tail"]
    ]
    counters.extend([p[f"n{j}_curve"][:, -1] for j in (110, 111, 116)])
    sat = p["sat"][:, :5].mean(1)
    old = np.column_stack([*counters, sat.reshape(len(sat), -1), optical(u)])
    x = old if w is None else np.column_stack([old, optical(w)])
    return x.astype(float)


def fit_group(x, ok, banks):
    out = np.zeros(len(x))
    models = []
    for b in np.unique(banks):
        idx = banks != b
        model = fit(x[idx], ok[idx].astype(float), True)
        out[~idx] = predict(x[~idx], model)
        models.append(model)
    return models, out


def score(x, models):
    return np.mean([predict(x, m) for m in models], axis=0)


def targets(rows):
    t = np.array([r["T"] or -1 for r in rows])
    visible = np.array([r["onset"] - r["start"] + 9.9 for r in rows])
    return t, (t > 0) & (visible >= t)


def compare(rows, s, cut):
    t, positive = targets(rows)
    accept = s > cut
    false = accept & ~positive
    a, b = [np.array([r[j] is not None for r in rows]) for j in ("origin", "anchor")]
    return dict(
        n=len(t),
        valid=int((accept & positive).sum()),
        middle=int((accept & (t >= 6) & (t < 8)).sum()),
        false=int(false.sum()),
        new=int((false & ~(a & b)).sum()),
        lost85=int((~accept & b & positive).sum()),
        brier=float(((sigmoid(s) - positive) ** 2).mean()),
    )


def safe_cut(rows, s):
    _, positive = targets(rows)
    return float(max(s[~positive]))


def baseline():
    from bancos126 import joined, FIT, CAL, DEV, ROOT, write, CACHE

    blocks = []
    for i, keys in enumerate([FIT, CAL, DEV]):
        rows, p, u, _, groups = joined(keys)
        x = observe(p, u)
        if i == 0:
            models, s = fit_group(x, targets(rows)[1], groups)
        else:
            s = score(x, models)
        blocks.append((rows, s))
        np.save(CACHE / f"127-{i}.npy", s)
    cut = max(safe_cut(r, s) for r, s in blocks[:2]) + 0.2
    result = dict(
        cut=cut,
        results=[compare(r, s, cut) for r, s in blocks],
        worstControl=[safe_cut(r, s) for r, s in blocks],
    )
    write(ROOT / "r127/Puro.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    baseline()
