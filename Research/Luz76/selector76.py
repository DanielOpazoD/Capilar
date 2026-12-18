"""Segundo nivel con relojes congelados. Solo desarrollo, con cinco particiones por mano."""

import json
from functools import lru_cache

import numpy as np
from capas66 import save
from scipy.optimize import minimize
from scipy.special import log_softmax, softmax

from bancos76 import HERE  # isort: skip
from archivo76 import DEV
from predecir76 import rows

FILE = HERE / "Selector.json"


def features(x, d, z):
    a = np.array(z["clock"])
    p = np.array(z["weights"])
    t = z["t"]
    k = d["kinetic"]["observed"]
    # La penalización de cada especialista se aprende de la misma manera. El orden
    # de las columnas representa el rango del reloj, nunca el intervalo verdadero.
    met = np.column_stack(
        [
            np.eye(4),
            np.log(0.025 + p),
            z["error"],
            z["choices"],
            abs(a - x["t"]),
            abs(a - d["t"]),
            abs(a - np.array(d["clock"])),
            abs(a - z["slow"]),
            abs(a - (k if k is not None else t)),
            (a - t),
            abs(a - t),
            (a - t) * (z["fail"] - 0.5) * 2,
            (a - t) * (z["remain"] - 0.07) * 16,
            (a - t) * (z["gradient"] - 1) * 0.6,
        ]
    )
    return np.clip(met, -3, 3), np.log(0.014 + p), a


def adjustment(x, d, z, t):
    delta = t - z["t"]
    return np.clip(
        np.array(
            [
                1,
                (t - 5) / 3,
                delta * 4,
                (x["t"] - t) * 2,
                (d["t"] - t) * 2,
                (z["general"] - t) * 3,
                (z["slow"] - t) * 2,
                (z["fail"] - 0.45) * 3,
                (z["remain"] - 0.05) * 20,
                (z["low"] - 0.03) * 20,
                (z["probability"] - 0.8) * 4,
                (z["tail"] - 0.07) * 16,
                z["split"] * 25,
                z["slope"],
                (z["gradient"] - 1) * 0.5,
                z["light"] * 0.25,
                z["spread"] * 2 - 0.5,
                (d["optics"]["chrom"] - 0.06) * 5,
                *z["weights"][:3],
            ]
        ),
        -1.5,
        1.5,
    )


def fit(items):
    assert all(r["group"] in DEV and r["T"] for r in items)
    data = [(r["x"], r["d"], r["z"]) for r in items]
    design, prior, clocks = map(
        np.stack, zip(*(features(*s) for s in data), strict=True)
    )
    time = np.array([r["T"] for r in items])
    error = np.abs(clocks - time[:, None])
    hits = error < 0.5
    unique = hits.sum(1) == 1
    goal = softmax(-error / 0.28 + hits * 0.65, axis=1)
    weight = np.where(unique, 2.6, 1.0) * np.where(time < 6, 1.8, 1.0)

    def cost(beta):
        logp = log_softmax(prior + design @ beta, axis=1)
        grad = np.einsum("ijk,ij,i->k", design, np.exp(logp) - goal, weight)
        return -((logp * goal).sum(1) @ weight) + 15.0 * (
            beta @ beta
        ), grad + 30.0 * beta

    r = minimize(cost, np.zeros(design.shape[2]), method="L-BFGS-B", jac=True)
    assert r.success
    p = softmax(prior + design @ r.x, axis=1)
    t = (p * clocks).sum(1)
    A = np.stack([adjustment(*s, v) for s, v in zip(data, t, strict=True)])
    beta = np.zeros(A.shape[1])
    for _ in range(24):
        w = np.array([1.0 if d["vote"] >= 1 else 0.36 for _, _, d in data])
        w *= 0.25 / np.maximum(0.25, abs(time - t - A @ beta))
        beta = np.linalg.solve(
            A.T @ (w[:, None] * A) + 28 * np.eye(len(beta)), A.T @ (w * (time - t))
        )
    return dict(
        route=r.x.tolist(), bias=beta.tolist(), n=len(time), unique=int(unique.sum())
    )


@lru_cache
def final():
    return json.loads(FILE.read_text())["parameters"]


def choose(x, d, z, beta=None):
    beta = final() if beta is None else beta
    a, b, v = features(x, d, z)
    p = softmax(b + a @ np.asarray(beta["route"]))
    t = float(p @ v)
    offset = float(np.clip(adjustment(x, d, z, t) @ beta["bias"], -0.35, 0.35))
    return dict(
        weights=p.tolist(),
        selected=int(p.argmax()),
        pick=float(v[p.argmax()]),
        mix=t,
        t=t + offset,
        offset=offset,
    )


def development():
    cases = [r for g in DEV for r in rows(g) if r["z"] and r["T"] is not None]
    folds = []
    for i in range(5):
        a = [r for r in cases if r["seed"] % 5 != i]
        b = [r for r in cases if r["seed"] % 5 == i]
        assert not {r["seed"] for r in a} & {r["seed"] for r in b}
        beta = fit(a)
        folds.append(dict(train=beta["n"], test=len(b), unique=beta["unique"]))
        for r in b:
            r["route"] = choose(r["x"], r["d"], r["z"], beta)
    report = {}
    for label, subset in [
        ("todo", cases),
        ("rápidos", [r for r in cases if r["T"] < 6]),
        ("lentos", [r for r in cases if r["T"] >= 6]),
        ("aceptados", [r for r in cases if r["75"]["valid"]]),
        (
            "sólidos",
            [r for r in cases if r["z"]["vote"] > 1.75 and r["d"]["vote"] > 1.75],
        ),
    ]:
        report[label] = audit(subset)
        s = report[label]
        print(
            label,
            s["n"],
            {
                k: (v["hits"], round(v["mae"], 3))
                for k, v in s["methods"].items()
                if v["mae"]
            },
        )
    save(
        FILE,
        dict(sources=list(DEV), folds=folds, parameters=fit(cases), validation=report),
    )


def audit(cases):
    def metrics(errors):
        a = np.asarray(errors)
        return dict(
            n=len(a),
            hits=int((a < 0.50).sum()),
            mae=float(a.mean()) if len(a) else None,
        )

    errors = {}
    single = []
    for r in cases:
        t = r["T"]
        z = r["z"]
        route = r["route"]
        clock = np.array(z["clock"])
        d = abs(clock - t)
        pair = {
            "general": z["general"],
            "75": r["d"]["t"],
            "mix": z["t"],
            "first": clock[z["selected"]],
            "pick": route["pick"],
            "combined": route["mix"],
            "calibrated": route["t"],
            "oracle": clock[d.argmin()],
        }
        if r["75"]["valid"]:
            pair["75C"] = r["before"]["t90"]
            s = route["t"] + r["q"]["start"] - r["before"]["onset"]
            old = r["before"]["t90"]
            pair["revised"] = old + 0.5 * (s - old) if abs(s - old) < 1.25 else old
        for k, v in pair.items():
            errors.setdefault(k, []).append(abs(t - v))
        if (d < 0.5).sum() == 1:
            single.append([d[z["selected"]], d[route["selected"]], abs(route["t"] - t)])
    return dict(
        n=len(cases),
        methods={k: metrics(a) for k, a in errors.items()},
        unique=len(single),
        uniqueHits=dict(
            zip(
                ("first", "pick", "calibrated"),
                (np.array(single).reshape(-1, 3) < 0.5).sum(0).tolist(),
                strict=True,
            )
        ),
    )


if __name__ == "__main__":
    development()
