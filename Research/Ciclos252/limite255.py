"""Pruebas pareadas fuera de campaña. Ninguna variante artificial selecciona umbrales."""

import numpy as np
from rutas252 import ROOT, T, DEV, write
from gemelos253 import development, twins, CUT
from contrafactual254 import learn, forecast, evidence


def empirical(diff, seed):
    values, j = np.unique(seed, return_inverse=True)
    win = (diff > 1e-8) + 0.5 * (abs(diff) <= 1e-8)
    rng = np.random.default_rng(255)
    weights = rng.exponential(size=(3000, len(values)))
    ratio = (weights @ np.bincount(j, win)) / (weights @ np.bincount(j))
    return dict(
        n=len(diff),
        hands=len(values),
        ties=int((abs(diff) <= 1e-8).sum()),
        order=float(win.mean()),
        interval=np.quantile(ratio, [0.025, 0.975]).tolist(),
        delta=float(np.median(diff)),
    )


def validate():
    f, pairs = development()
    x = f["profile"]
    folds = f["g"][pairs[:, 0]]
    pred = np.zeros((len(x), 9))
    scenarios = [
        (1, 0),
        (0.5, 0),
        (0.25, 0),
        (0.10, 0),
        (0, 0),
        (1, 0.05),
        (0.25, 0.05),
        (0.10, 0.05),
    ]
    tests = {str(s): np.zeros((len(pairs), 4)) for s in scenarios}
    for k in DEV:
        val = folds == k
        m = learn(x, pairs[~val])
        pred[f["g"] == k] = evidence(x[f["g"] == k], m)
        for strength, step in scenarios:
            a, b = twins(x, pairs[val], strength, step=step)
            if strength == 1 and step == 0:
                assert all(
                    np.array_equal(i, j)
                    for i, j in zip(forecast(a, m)[:2], forecast(b, m)[:2])
                )
            left, right = evidence(a, m), evidence(b, m)
            if strength == 0:
                assert np.array_equal(left, right)
            tests[str((strength, step))][val] = np.column_stack(
                [left[:, 0] - right[:, 0], left[:, 1], left[:, 0], right[:, 0]]
            )
        print("Excluida", k, flush=True)
    out = {}
    for key, z in tests.items():
        d, g, a, b = z.T
        out[key] = dict(
            **empirical(d, pairs[:, 2]),
            gap=float(np.median(g)),
            correct=int(((a > 0) & (b < 0)).sum()),
            false=int((b > 0).sum()),
            swapped=float((d < -1e-8).mean() + 0.5 * (abs(d) <= 1e-8).mean()),
        )
    diff = pred[pairs[:, 0], 0] - pred[pairs[:, 1], 0]
    out["original"] = empirical(diff, pairs[:, 2])
    out["low"] = empirical(
        diff[pred[pairs[:, 0], 1] < 1], pairs[pred[pairs[:, 0], 1] < 1, 2]
    )
    out["high"] = empirical(
        diff[pred[pairs[:, 0], 1] >= 1], pairs[pred[pairs[:, 0], 1] >= 1, 2]
    )
    np.save(T / "oof254.npy", pred)
    np.savez(ROOT / "Modelo254.npz", **learn(x, pairs))
    write(ROOT / "Gemelos253.json", out)
    print({k: round(v["order"], 3) for k, v in out.items()})


if __name__ == "__main__":
    validate()
