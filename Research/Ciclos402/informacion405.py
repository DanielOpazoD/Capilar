"""Separabilidad esperada de un par. Estimación por video, sin usar la contraparte en inferencia."""

import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Pesos405.json"


def descriptors(x):
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
        raise ValueError("Perfil no válido")
    a = x[:, 23:].astype(float)
    loc = a[:, :, 80:93]
    center = np.median(loc, axis=2)
    changes = np.diff(loc, axis=1)
    common = np.median(changes, axis=2)
    noise = np.median(abs(changes - common[:, :, None]), axis=(1, 2))
    rough = np.median(abs(np.diff(center, n=2, axis=1)), axis=1)
    drift = center[:, :4].mean(1) - center[:, -4:].mean(1)
    across = np.median(np.std(loc, axis=2), axis=1)
    return np.stack(
        [a[:, :, j].mean(1) for j in (72, 73, 75, 76, 95, 96, 100, 107, 122, 123)]
        + [
            noise,
            rough,
            drift,
            across,
            np.std(common, axis=1),
            np.median(abs(common), axis=1),
            np.median(abs(x[:, :3, 80:93]), axis=(1, 2)),
        ],
        axis=1,
    )


def design(d, m, s):
    x = ((d - m) / s).clip(-3, 3)
    return np.c_[np.ones(len(x)), x, np.abs(x)]


def sigmoid(t):
    return 1 / (1 + np.exp(-np.clip(t, -30, 30)))


def fit(d, y):
    m = d.mean(0)
    s = d.std(0).clip(0.0001)
    x = design(d, m, s)
    w = np.zeros(x.shape[1])
    reg = np.eye(len(w)) * len(y) * 0.02
    reg[0, 0] = 0
    for _ in range(15):
        p = sigmoid(x @ w)
        w -= np.linalg.solve((x.T * (p * (1 - p))) @ x + reg, x.T @ (p - y) + reg @ w)
    return {"m": m.tolist(), "s": s.tolist(), "w": w.tolist()}


@lru_cache
def weights():
    return json.loads(FILE.read_text())


def predict(x):
    p = weights()
    return sigmoid(design(descriptors(x), p["m"], p["s"]) @ p["w"])


def context(x):
    q = predict(x)
    out = []
    for z, prob in zip(x, q, strict=True):
        # Los tiempos de las 38 ventanas son relativos al comienzo estimado de la retirada.
        u = z[26:33, 96:108].astype(float)
        w = u[:, 0]
        avg = w @ u / max(w.sum(), 1e-6)
        out.append(
            {
                "info": float(prob),
                "postVote": float(0.5 + 0.5 * avg[5]),
                "support": float(w.mean()),
                "progress": float(avg[2]),
                "central": float(avg[6]),
                "outer": float(avg[7]),
                "correction": float(z[26:, 122].mean()),
            }
        )
    return out


def main():
    from datos402 import V

    rr = json.loads((V / "previos.json").read_text())
    scores = np.array(
        [w["latest"]["event"] for w in json.loads((V / "previas.json").read_text())]
    )
    x = np.load(V / "features.npy", mmap_mode="r")
    groups = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(rr):
        if r["m"]["valid"] and r["latent"] and r["case"] in ("llega", "detenida"):
            groups[r["seed"], r["family"], r["light"], r.get("motion"), r.get("crf")][
                r["case"]
            ].append(i)
    pairs = []
    for group in groups.values():
        if len(group["llega"]) == len(group["detenida"]) == 1:
            a, b = group["llega"][0], group["detenida"][0]
            d = np.array(rr[b]["latent"])
            if (
                rr[a]["T"]
                and rr[a]["T"] >= 5
                and np.max(abs(np.maximum(rr[a]["latent"], d.min()) - d)) < 2e-5
            ):
                pairs.append((a, b))
    a, b = np.array(pairs).T
    label = (scores[a] - scores[b] > 0.05).astype(float)
    train = a < 8744
    d = descriptors(x)
    p = fit(np.vstack((d[a[train]], d[b[train]])), np.tile(label[train], 2))
    FILE.write_text(json.dumps(p, indent=2) + "\n")
    weights.cache_clear()
    prob = predict(x)
    output = {}
    for k, mask in [("development", train), ("screen", ~train)]:
        ids, truth = a[mask], label[mask]
        groups = np.array_split(prob[ids].argsort(), 4)
        output[k] = {
            "pairs": len(ids),
            "observed": float(truth.mean()),
            "brier": float(np.mean((truth - prob[ids]) ** 2)),
            "constant": float(np.mean((truth - label[train].mean()) ** 2)),
            "quartiles": [
                [len(ix), float(prob[ids][ix].mean()), float(truth[ix].mean())]
                for ix in groups
            ],
        }
    (HERE / "Info405.json").write_text(json.dumps(output, indent=2) + "\n")
    print(output)


if __name__ == "__main__":
    main()
