"""Probabilidad de cruce contra detenciones cercanas y error condicional del reloj."""

import numpy as np
from evidencia182 import logistic, apply
from tiempo226 import learn, shift
import bosque231 as forest
from caracteristicas237 import features
from rutas234 import DEV, T, LAST, ROOT, write
import sys


def fit(f, t, y, keep, accepted):
    pos = np.isfinite(t)
    critical = (y[:, 0] > 0) & ~pos
    j = f["joint"]
    confirm = []
    for i in range(3):
        valid = f["valid"][:, i] & keep
        # Las tres comparaciones se ajustan sin datos de las ventanas posteriores al corte.
        confirm.append(logistic(f["stage"][valid, i], pos[valid], 75))
    selected = keep & (pos | critical)
    hit = abs(f["t"] - t) < 0.5
    good = keep & pos
    stable = good & (accepted | ((f["prior"] > 1) & (f["risk"] > 2)))
    model = dict(
        physical=confirm,
        cross=logistic(j[keep], pos[keep], 58),
        stop=logistic(j[selected], pos[selected], 80),
        hit=logistic(j[good], hit[good], 70),
        clock=learn(f["time"], t, f["t"], stable),
    )
    return model, forest.export(forest.train(j, t, f["t"], keep, accepted))


def estimate(f, m, tree):
    local = np.column_stack(
        [
            np.where(f["valid"][:, i], apply(f["stage"][:, i], p), -30.0)
            for i, p in enumerate(m["physical"])
        ]
    )
    scores = np.column_stack(
        [apply(f["joint"], m[name]) for name in ("cross", "stop", "hit")]
    )
    extra = forest.apply(f["joint"], tree)
    return np.column_stack([local, scores, shift(f["time"], m["clock"]), extra])


def summary(f, z0, z1):
    return {
        k: f[k]
        for k in (
            "valid",
            "t",
            "c",
            "h",
            "prior",
            "risk",
            "near",
            "accuracy",
            "tail",
            "spread",
            "delay",
            "med",
            "old",
        )
    } | dict(cv=z0, full=z1)


def train(d, net):
    t = d["t"]
    g = d["g"]
    y = d["y"]
    f = features(d, net, (d["stage"], d["valid"], d["raw"]))
    full = np.ones(len(t), bool)
    model, tree = fit(f, t, y, full, d["admitted"])
    z = estimate(f, model, tree)
    cross = np.zeros_like(z)
    for k in DEV:
        test = g == k
        part = {name: value[test] for name, value in f.items()}
        cross[test] = estimate(part, *fit(f, t, y, ~test, d["admitted"]))
        print("Exclusión", k, flush=True)
    return (
        summary(f, cross, z)
        | dict(target=t, g=g, t2=d["t2"], admitted=d["admitted"], close=y[:, 0] > 0),
        model,
        tree,
    )


if __name__ == "__main__":
    d = dict(np.load(T / "desarrollo.npz"))
    if "--ensayo" in sys.argv:
        q = np.load(LAST / "pronostico.npz")["n"]
        result, _, _ = train(d, q)
        np.savez(T / "piloto.npz", **result)
    else:
        import torch
        from inferir236 import infer

        torch.set_num_threads(1)
        q = np.concatenate([infer(v) for v in np.array_split(d["x"], 8)])
        np.savez(T / "pronostico.npz", n=q)
        result, model, tree = train(d, q)
        write(ROOT / "Modelo237.json", model)
        np.savez_compressed(ROOT / "Bosque237.npz", **tree)
        np.savez(T / "ajuste.npz", **result)
