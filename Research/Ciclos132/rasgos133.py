"""Resúmenes de cada toma. Fechas, evidencia y condiciones se guardan separadas."""

import numpy as np
from evidencia108 import sigmoid
from motor129 import yes
from bancos132 import outputs, historical, folder, source, PAST, past, validate
from puerta127 import targets


def condition(x):
    # Estabilidad relativa, cambios locales, contraste y dispersión espacial.
    a = x[:, :, 192:].reshape(len(x), 38, 13, 4)
    color = a[:, :, :, :3]
    c = color - color.mean(2, keepdims=True)
    ref = x[:, :, 178:181] - x[:, :, 185:188]
    jumps = np.abs(np.diff(color, axis=1)).mean((2, 3))
    grad = np.abs(np.diff(c, axis=1)).mean((2, 3))
    return np.column_stack(
        [
            x[:, 0, 172:175],
            a[:, :, :, 3].mean((1, 2)),
            color[:, :3].mean((1, 2)),
            color[:, -3:].mean((1, 2)),
            np.abs(c).mean((1, 2, 3)),
            np.abs(ref).mean((1, 2)),
            np.abs(np.diff(ref, axis=1)).mean((1, 2)),
            jumps.mean(1),
            jumps.max(1),
            grad.mean(1),
            grad.max(1),
            grad[:, -9:].mean(1),
            grad.std(1),
            np.abs(np.diff(c, n=2, axis=1)).mean((1, 2, 3)),
        ]
    )


def time_features(w):
    return np.column_stack(
        [
            w["refined"],
            w["direct"].mean(1),
            w["condition"].mean(1),
            w["local"].mean(1),
            w["width"],
            w["dateStd"],
            w["peakMass"],
        ]
    )


def signal(w):
    d = w["deficit"]
    return np.column_stack(
        [
            w["exists"],
            w["vote"],
            w["curve"][:, -1],
            w["logit"],
            w["voteStd"],
            w["odds"],
            w["dspread"][:, -4:].mean(1),
            d[:, -1],
            d[:, -4:].mean(1),
            d[:, -8:-4].mean(1) - d[:, -4:].mean(1),
            w["kinetics"][:, -3:].mean(1),
            w["scale"][:, -5:].mean((1, 2)),
            w["rgb"][:, -5:].mean((1, 2)),
        ]
    )


def features(a, b, e, s, p, u, w, x):
    ref, current, raw, mixed, g = outputs(a, b, e, s, p, u, w)
    original = np.array([v["t90"] if v else r for v, r in zip(b, mixed)])
    proposed = np.array([v["t90"] if v else r for v, r in zip(ref, raw)])
    dates = np.column_stack(
        [
            mixed,
            proposed,
            original,
            w["refined"][:, 3],
            w["refined"].mean(1),
            w["condition"].mean(1),
        ]
    )
    legacy = np.column_stack(
        [p[f"n{j}_curve"][:, -1] for j in (110, 111, 116)]
        + [u["vote"].mean(1), u["mass"].mean(1)]
    )
    context = condition(x)
    pure = np.column_stack(
        [
            legacy,
            u["logit"],
            u["odds"],
            signal(w),
            context,
            g["score"],
            g["quality"],
            g["alert"],
            g["disagreement"],
        ]
    )
    space = np.column_stack(
        [
            time_features(w),
            p["v"][:, 1],
            p["n110_late"],
            p["n111_peak"],
            p["n116_late"],
            u["expected"].mean(1),
        ]
    )
    return (
        dict(
            a=yes(a),
            b=yes(b),
            cur=yes(current),
            c124=yes(ref),
            margin=g["margin"],
            clipped=g["clipped"],
            quality=g["quality"],
            vote=g["consensus"],
            d=dates,
            context=context,
            signals=pure,
            space=space,
        ),
        ref,
        current,
    )


def add134(w):
    q = w["q"]
    prob = w["prob"]
    # Comparar pronósticos que ya vencieron con la estimación al llegar a la ventana.
    drift = []
    for j, k in enumerate([2, 4, 8], start=1):
        err = q[:, k:, 0, 1] - q[:, :-k, j, 1]
        drift.extend(
            [
                err.mean(1),
                np.abs(err).mean(1),
                np.abs(err[:, -5:]).mean(1),
                err[:, -5:].mean(1),
            ]
        )
    remaining = np.column_stack(
        [
            q[:, -4:, 0].mean(1),
            prob[:, -4:, 0].mean(1),
            prob[:, -1, 0],
            w["qStd"][:, -4:, 0].mean(1),
            *drift,
        ]
    )
    return dict(
        newSignals=np.column_stack([signal(w), remaining]),
        newSpace=time_features(w),
        newD=np.column_stack(
            [w["refined"][:, 3], w["refined"].mean(1), w["condition"].mean(1)]
        ),
        terminal=sigmoid(w["exists"]).mean(1),
    )


def prepare(k):
    loc = folder(k)
    loc.mkdir(parents=True, exist_ok=True)
    rr, *args = historical(k)
    x = np.load(source(k) / "x.npy")
    data, ref, current = features(*args, x)
    if k in past.NEW:
        validate(k, rr, ref, current)
    t, ok = targets(rr)
    np.savez(
        loc / "133.npz",
        **data,
        t=t,
        ok=ok,
        hands=np.array([str(r["seed"]) for r in rr]),
    )
    print(k, len(t), flush=True)


if __name__ == "__main__":
    import time

    for k in PAST:
        while not (source(k) / "rows.json").exists():
            time.sleep(3)
        prepare(k)
