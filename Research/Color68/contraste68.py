"""Diagnóstico exploratorio, sin conexión al lector. El corrector se aplica a un solo video."""

import sys

import numpy as np
from relevo67 import read

from banco68 import HERE, OUT, ROOT, save, sha
from decisiones68 import POLICY
from inferir68 import groups
from replica68 import REPS

FILE = HERE / "Contraste.json"


def features(pix, rest, delta):
    x = pix.astype(float)
    y = rest.astype(float)[:, None]

    def fields(v):
        return [
            v[:, :, group].mean(-2)
            for group in (slice(0, 5), slice(5, 13), slice(13, 21), slice(21, 36), slice(36, 40))
        ]

    inputs = []
    for u in (x - y, (x / 255.0) ** 2.2 - (y / 255.0) ** 2.2, np.log(x + 8) - np.log(y + 8)):
        inputs.extend(fields(u))
        inputs.extend(fields(u - u.mean(-1, keepdims=True)))
    for g in (slice(0, 13), slice(13, 21), slice(21, 36)):
        inputs.extend(((x - y)[:, :, g].std(-2), np.broadcast_to(y, x.shape)[:, :, g].mean(-2)))
    inputs.extend((delta.mean(-2), delta.std(-2)))
    return np.concatenate(inputs, axis=-1), delta[..., 1:].mean((-1, -2))


def predict(f, base, model):
    # El valor ideal y el segundo video no se necesitan en inferencia.
    if model is None:
        return base
    z = (f - np.asarray(model["mu"])) / np.asarray(model["sd"])
    return base + z @ np.asarray(model["w"]) + model["intercept"]


def samples(names, fit):
    for k in names:
        for _, seed, batch in groups(read(ROOT / f"{k}.json")):
            assert len(batch) == 6 and [r["case"] for r in batch[:4]] == [
                "lento",
                "gemelo",
                "corto",
                "detenido",
            ]
            with (
                np.load(ROOT / k / f"{seed}.npz") as gt,
                np.load(ROOT / f"puntos/{seed}.npz") as p,
                np.load(ROOT / f"color/{seed}.npz") as net,
            ):
                clean = gt["clean"]
                target = (clean - clean[:, :1])[..., 1:].mean((-1, -2))
                pix = p["pix"]
                rest = p["rest"]
                raw = (pix[:, :, :13, 1:] - rest[:, None, :13, 1:]).mean((-1, -2))
                f, base = features(pix, rest, net["delta"].mean(1))
                t = gt["g"][..., 1]
                valid = (
                    p["ok"][:, None] & (p["visible"] > 0.55).all(-1) & (gt["z"][..., 2] >= 0.5).all(-1)
                )
                mask = valid & (t >= (6.0 if fit else 9.25)) & (t <= 10)
                yield f, base, target, mask, raw


def fit():
    x, y, p, q = [], [], [], []
    for f, b, t, m, _ in samples(("ajuste",), True):
        x.append(f[m])
        y.append((t - b)[m])
        for i in (0, 2):
            both = m[i + 1] & m[i]
            p.append((f[i + 1] - f[i])[both])
            q.append(((t - b)[i + 1] - (t - b)[i])[both])
    x, y, p, q = map(np.concatenate, (x, y, p, q))
    mu = x.mean(0)
    sd = np.maximum(x.std(0), 1.0e-5)
    a = (x - mu) / sd
    d = p / sd
    models = [dict(weight=None, model=None)]
    for weight in (0, 1, 4, 16, 64):
        left = a.T @ a / len(x) + weight * d.T @ d / len(p) + 0.003 * np.eye(len(sd))
        right = a.T @ (y - y.mean()) / len(x) + weight * d.T @ q / len(p)
        w = np.linalg.solve(left, right)
        models.append(
            dict(
                weight=weight,
                model=dict(mu=mu.tolist(), sd=sd.tolist(), w=w.tolist(), intercept=float(y.mean())),
            )
        )
    return models


def assess(data, model, raw=False):
    err = []
    pairs = []
    for f, b, t, m, camera in data:
        z = camera if raw else predict(f, b, model)
        err.extend(float(abs((z[i] - t[i])[v].mean())) for i, v in enumerate(m) if v.any())
        both = m[0] & m[1]
        if not both.any():
            continue
        pairs.append((float((z[1] - z[0])[both].mean()), float((t[1] - t[0])[both].mean())))
    v, w = np.asarray(pairs).T
    return dict(
        videos=len(err),
        n=len(v),
        mae=float(np.mean(err)),
        pairMae=float(np.mean(abs(v - w))),
        mean=float(v.mean()),
        ideal=float(w.mean()),
        greater=int((v > 0).sum()),
        ties=int((v == 0).sum()),
    )


def main():
    tag = dict(
        source=sha(HERE / "contraste68.py"), protocol=sha(HERE / "Contraste.md"), policy=sha(POLICY)
    )
    if sys.argv[1] == "fijar":
        models = fit()
        data = list(samples(("limites",), False))
        for a in models:
            a["result"] = assess(data, a["model"])
        options = [a for a in models if a["result"]["mae"] <= models[0]["result"]["mae"] + 0.10]
        best = min(
            options, key=lambda x: (-x["result"]["greater"], x["result"]["pairMae"], x["result"]["mae"])
        )
        result = dict(
            **tag, selection=best, limits=[dict(weight=v["weight"], **v["result"]) for v in models]
        )
        if FILE.exists():
            assert read(FILE) == result
        else:
            save(FILE, result)
        print(result["limits"], best["weight"])
    elif sys.argv[1] == "replica":
        params = read(FILE)
        assert all(params[k] == v for k, v in tag.items())
        data = list(samples(REPS, False))
        result = dict(
            policy=sha(FILE),
            raw=assess(data, None, True),
            primary=assess(data, None),
            auxiliary=assess(data, params["selection"]["model"]),
        )
        save(HERE / "Contraste-replica.json", result)
        save(OUT / "Contraste-replica.json", result)
        print(result)
    else:
        raise ValueError("Usar fijar o replica")


if __name__ == "__main__":
    main()
