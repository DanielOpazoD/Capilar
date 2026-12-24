"""Estimadores auxiliares por exclusión de banco y ajuste sobre los seis bancos históricos."""

import json

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata

from espacio433 import WEIGHTS, basis, features, results, score
from etiquetas434 import BANKS, BUILD, FILE, HERE, rows

Z6 = BUILD / "ciclos432"


def fit(x, y, ridge, pairs=None):
    center = x.mean(axis=0)
    scale = x.std(axis=0).clip(0.005)
    u = basis(x, center, scale)
    z = np.column_stack([np.ones(len(u)), u])
    if pairs is not None:
        i, j = pairs.T
        assert (y[i] == 1).all() and (y[j] == 0).all()
        z = np.concatenate([z, z[i] - z[j]])
        y = np.r_[y, np.ones(len(i))]

    def obj(w):
        a = z @ w
        return (np.logaddexp(0, a) - a * y).sum() + 0.5 * ridge * (
            w[1:] @ w[1:]
        ), z.T @ (expit(a) - y) + ridge * np.r_[0, w[1:]]

    fit = minimize(
        obj,
        np.zeros(z.shape[1]),
        jac=True,
        method="L-BFGS-B",
        options={"maxiter": 500, "ftol": 1.0e-8},
    )
    if not fit.success:
        raise RuntimeError(fit.message)
    return center, scale, fit.x


def assess(y, p):
    n = y.sum()
    m = len(y) - n
    area = (rankdata(p) @ y - n * (n + 1) / 2) / (n * m)
    return {
        "n": len(y),
        "positive": int(n),
        "auc": float(area),
        "brier": float(np.mean((y - p) ** 2)),
        "mean": float(p.mean()),
        "constant": float(y.mean() * (1 - y.mean())),
    }


def prepare():
    video = np.load(Z6 / "screen.npy", mmap_mode="r", allow_pickle=False)
    labels = json.loads(FILE.read_text())
    assert video.shape == (5760, 38, 124) and set(labels) == set(map(str, BANKS))
    cases = []
    index = []
    paired = []
    loss = []
    for n in BANKS:
        r, twins = rows(n)
        ids = {a["key"]: len(cases) + i for i, a in enumerate(r)}
        cases += r
        index += [n] * len(r)
        loss.extend([-1] * len(r))
        for p in twins:
            i, j = ids[p["key"]], ids[p["control"]]
            assert cases[i]["case"] == "llega" and cases[j]["case"] == "detenida"
            assert loss[i] == loss[j] == -1
            paired.append([i, j])
            loss[i] = loss[j] = int(labels[str(n)][p["key"]][0] == 0)
    assert len({r["seed"] for r in cases}) == 288
    assert all(
        (l < 0) == (r["case"] == "nula") for l, r in zip(loss, cases, strict=True)
    )
    good = np.array([bool(int(r["valid"])) for r in cases])
    assert np.array_equal(good, np.any(video[:, :, 36:49] != 0, axis=(1, 2)))
    y = np.array([float(r["case"] == "llega") for r in cases])
    a, p = map(
        np.concatenate,
        zip(
            *(features(video[k : k + 256]) for k in range(0, len(video), 256)),
            strict=True,
        ),
    )
    return a, p, y, np.array(loss), np.array(index), good, np.array(paired)


def main():
    a, p, y, lost, bank, good, mates = prepare()
    models = [
        ("cross", a, y, 95),
        ("lost", a, lost, 55),
        ("peak", p, y, 25),
        ("peakLost", p, lost, 25),
    ]
    preds = {}
    parameters = {}
    train_arms = {}
    report = {}
    for name, x, label, ridge in models:
        mask = good & (label >= 0)
        estimates = np.full(len(bank), np.nan)

        def model(select, x=x, label=label, ridge=ridge):
            pairs = None
            if label is y:
                local = mates[select[mates].all(axis=1)]
                pairs = (np.cumsum(select) - 1)[local]
            return fit(x[select], label[select], ridge, pairs)

        for n in BANKS:
            test = bank == n
            estimates[test] = score(x[test], model(mask & ~test))
        assert np.isfinite(estimates).all()
        preds[name] = estimates
        report[name] = {}
        for n in (*BANKS, "all"):
            z = mask if n == "all" else mask & (bank == n)
            d = assess(label[z], estimates[z])
            i, j = mates[z[mates].all(axis=1)].T
            if label is y:
                d["pairs"] = len(i)
                diff = estimates[i] - estimates[j]
                d["ordered"] = float(
                    ((diff > 1e-5).sum() + 0.5 * (abs(diff) <= 1e-5).sum()) / len(i)
                )
                d["separated"] = int(
                    ((estimates[i] >= 0.5) & (estimates[j] < 0.5)).sum()
                )
            else:
                d["positivePairs"] = int(label[i].sum())
                d["aucPerPair"] = assess(label[i], (estimates[i] + estimates[j]) / 2)[
                    "auc"
                ]
            report[name][str(n)] = d
        print(name, report[name]["all"], flush=True)
        if name in ("cross", "lost"):
            train_arms[name] = model(mask)
            for key, arr in zip(
                ("center", "scale", "weights"), train_arms[name], strict=True
            ):
                parameters[name + key] = arr
    np.savez_compressed(WEIGHTS, **parameters)
    (HERE / "Espacio433.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    with (Z6 / "espacio433.jsonl").open("w") as stream:
        for d in results(a, preds["cross"], preds["lost"]):
            stream.write(json.dumps(d, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
