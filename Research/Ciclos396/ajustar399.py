"""Estimar cuánto varía el contraste de cada zona al intervenir sobre la luz."""

import json

import numpy as np

from local399 import WEIGHTS, fields


def fit():
    import banco378
    from ajustar392 import paired
    from perfiles366 import get

    X, Y, counts = [], [], {}
    for tag in ("oldExamen", "oldReplica", "examen", "replica"):
        rr, z = (
            get(tag)
            if tag.startswith("old")
            else (banco378.read(tag), banco378.profiles(tag))
        )
        a, b = paired(rr, z)
        assert all(
            rr[i]["raw"] == rr[j]["raw"] and rr[i]["light"] != rr[j]["light"]
            for i, j in zip(a, b, strict=True)
        )
        y, x, _ = fields(z)
        X.append((x[a] - x[b]).reshape(-1, 13, x.shape[-1]))
        Y.append((y[a] - y[b]).reshape(-1, 13))
        counts[tag] = [len({r["seed"] for r in rr}), len(a)]
    xx = np.concatenate(X)
    yy = np.concatenate(Y)
    coefficients = []
    for i in range(13):
        x, y = np.ascontiguousarray(xx[:, i]), yy[:, i]
        # Mayor contracción para las referencias internas, susceptibles de contener tejido.
        ridge = len(y) * np.diag([0.5] * 8 + [3.0] * 7)
        c = np.zeros(x.shape[1])
        for _ in range(5):
            w = 1 / np.maximum(1, abs(y - x @ c) / 1.8)
            c = np.linalg.solve(x.T @ (w[:, None] * x) + ridge, x.T @ (w * y))
        coefficients.append(c.round(7).tolist())
    return {"groups": counts, "coefficients": coefficients}


if __name__ == "__main__":
    data = fit()
    print(data["groups"])
    content = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if WEIGHTS.exists():
        assert WEIGHTS.read_text() == content
    else:
        WEIGHTS.write_text(content)
