"""Riesgo óptico por toma, destinado exclusivamente a diagnóstico exploratorio."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PARAMS = HERE / "Pesos440.json"
INPUTS = ("snr", "noise", "quality", "amplitude", "clip", "support", "conflict")


def features(z):
    """Una fila por perfil válido, sin tiempos de referencia ni información de su pareja."""
    g, b = (np.asarray(z[k], float) for k in ("g", "b"))
    n = len(g)
    if g.shape != (n, 38, 13) or b.shape != g.shape:
        raise ValueError("Perfil óptico incompatible")
    columns = [np.asarray(z[k], float) for k in INPUTS]
    for v in (0.74 * g + 0.26 * b, b - 1.25 * g):
        diff = np.abs(np.diff(v, axis=1))
        second = np.abs(np.diff(v, n=2, axis=1))
        neighbor = np.abs(v - np.median(v, axis=2, keepdims=True))
        columns.extend(
            [
                np.median(v[:, :4], axis=(1, 2)),
                np.median(v[:, -6:], axis=(1, 2)),
                np.median(neighbor, axis=(1, 2)),
                np.median(diff, axis=(1, 2)),
                np.mean(diff < 0.01, axis=(1, 2)),
                np.mean(diff < 0.10, axis=(1, 2)),
                np.median(second, axis=(1, 2)),
                np.percentile(second, 90, axis=(1, 2)),
            ]
        )
    x = np.column_stack(columns)
    if x.shape != (n, 23) or not np.isfinite(x).all():
        raise ValueError("Variables de riesgo no válidas")
    return x


def design(x, model):
    v = ((x - model["mean"]) / model["sd"]).clip(-3.0, 3.0)
    return np.column_stack((np.ones(len(v)), v))


def sigmoid(z):
    return 1 / (1 + np.exp(-z.clip(-35, 35)))


def fit(x, y):
    if len(x) != len(y) or not (np.any(y > 0) and np.any(y == 0)):
        raise ValueError("Se requieren ambas clases")
    model = {"mean": x.mean(0).tolist(), "sd": x.std(0).clip(1e-5).tolist()}
    z = design(x, model)
    # Penalización fija antes de comparar los dos bancos.
    reg = np.diag([0.0] + [100.0] * (z.shape[1] - 1))
    w = np.zeros(z.shape[1])
    for _ in range(15):
        p = sigmoid(z @ w)
        h = z.T @ (z * (p * (1 - p))[:, None]) + reg
        grad = z.T @ (p - y) + reg @ w
        w -= np.linalg.solve(h, grad).clip(-0.8, 0.8)
    model["coef"] = w.tolist()
    return model


def apply(x, m):
    return sigmoid(design(x, m) @ m["coef"])


@lru_cache
def load():
    return json.loads(PARAMS.read_text())


def predict(z):
    valid = np.asarray(z["valid"], bool)
    x = features(z)
    if valid.shape != (len(x),):
        raise ValueError("Máscara inválida")
    return [
        float(score) if ok else None
        for score, ok in zip(apply(x, load()), valid, strict=True)
    ]


def profiles():
    import banco436
    import banco436r

    out = {}
    for bank in (banco436, banco436r):
        for tag in bank.GROUPS:
            z = bank.profiles(tag)
            assert np.all(z["valid"])
            rr = bank.read(tag)
            for r, x in zip(rr, features(z), strict=True):
                assert r["key"] not in out
                out[r["key"]] = x
    assert len(out) == 1920
    return out


def assessment(y, p, constant):
    e = ((p - y) ** 2).mean()
    b = ((constant - y) ** 2).mean()
    pos = p[y == 1][:, None]
    neg = p[y == 0][None, :]
    return {
        "n": len(y),
        "events": int(y.sum()),
        "observed": float(y.mean()),
        "forecast": float(p.mean()),
        "brier": float(e),
        "constantBrier": float(b),
        "auc": float(((pos > neg) + 0.5 * (pos == neg)).mean())
        if len(pos) and neg.shape[1]
        else None,
    }


def train():
    from compresion440 import EPS, read

    xx = profiles()
    arr = []
    for (bank, seed, *_), scene in read().items():
        # Si la propia fuente RGB no tiene el signo esperado, queda fuera de esta pregunta.
        if float(scene[0, 0]["local"]) <= EPS:
            continue
        for c in (18, 28):
            r = scene[0, c]
            target = int(float(r["local"]) <= EPS)
            for key in ("arrival", "control"):
                arr.append((bank, seed, c, key, target, *xx[r[key]]))
    bank = np.array([r[0] for r in arr])
    seed = np.array([r[1] for r in arr])
    crf = np.array([r[2] for r in arr])
    case = np.array([r[3] for r in arr])
    y = np.array([r[4] for r in arr])
    x = np.array([r[5:] for r in arr])
    p = np.zeros(len(y))
    constant = np.zeros(len(y))
    for name in ("436", "436R"):
        test = bank == name
        assert not set(seed[test]).intersection(seed[~test])
        p[test] = apply(x[test], fit(x[~test], y[~test]))
        constant[test] = y[~test].mean()
    d = {
        name: assessment(y[mask], p[mask], constant[mask])
        for name, mask in [
            ("all", bank != ""),
            ("436", bank == "436"),
            ("436R", bank == "436R"),
            ("18", crf == 18),
            ("28", crf == 28),
            ("arrival", case == "arrival"),
            ("control", case == "control"),
        ]
    }
    # La compresión declarada solo se usa como contraste descriptivo al evaluar.
    d["byCompression"] = {str(c): float(y[crf == c].mean()) for c in (18, 28)}
    d["excluded"] = 1536 - len(y)
    d["hands"] = len(set(seed))
    d["features"] = x.shape[1]
    (HERE / "Riesgo440.json").write_text(
        json.dumps(d, indent=1, allow_nan=False) + "\n"
    )
    PARAMS.write_text(json.dumps(fit(x, y), indent=1, allow_nan=False) + "\n")
    print(d)


if __name__ == "__main__":
    train()
