"""Respuesta cromática externa por región, estimada en películas históricas."""

import json
from pathlib import Path

import numpy as np


def paired(rows, z):
    def key(r):
        return r["seed"], r["raw"], r.get("motion", 0), r["crf"]

    stable = {key(r): i for i, r in enumerate(rows) if r["light"] == "estable"}
    assert len(stable) == sum(r["light"] == "estable" for r in rows)
    return np.array(
        [
            (i, stable[key(r)])
            for i, r in enumerate(rows)
            if r["light"] != "estable"
            and z["valid"][i]
            and z["valid"][stable[key(r)]]
            and abs(z["start"][i] - z["start"][stable[key(r)]]) < 1e-5
        ]
    ).T


def fit():
    from luz378 import _COEF, _chroma, _project
    from perfiles366 import get

    xs, ys = [], []
    for tag in ("oldExamen", "oldReplica"):
        rows, z = get(tag)
        a, b = paired(rows, z)
        r = z["ref"].astype(float)
        raw = (
            0.74 * z["g"]
            + 0.26 * z["b"]
            + _project(_chroma((r @ _COEF).clip(-20, 20)))[:, :, None]
        )
        external = _chroma(r[:, :, :3])
        clean = (z["confidence"][:, :, 0] >= 0.4) & (z["confidence"][:, :, 3] >= 2)
        keep = clean[a] & clean[b]
        xs.append((external[a] - external[b])[keep])
        ys.append((raw[a] - raw[b])[keep])
        print(tag, len(a), keep.sum())
    x, y = np.concatenate(xs), np.concatenate(ys)
    # Contracción hacia la proyección cromática nominal y pérdida robusta por zona.
    prior = np.array([0.74, 0.26])
    ridge = np.eye(2) * 0.32 * len(x)
    result = []
    for v in y.T:
        c = prior
        for _ in range(6):
            w = 1 / np.maximum(1, abs(v - x @ c) / 2.0)
            c = np.linalg.solve(
                x.T @ (w[:, None] * x) + ridge, x.T @ (w * v) + ridge @ prior
            )
        result.append(c)
    return {"inverse": _COEF.tolist(), "response": np.asarray(result).round(7).tolist()}


if __name__ == "__main__":
    content = json.dumps(fit(), indent=2, allow_nan=False) + "\n"
    path = Path(__file__).with_name("Respuesta392.json")
    if path.exists():
        assert path.read_text() == content
    else:
        path.write_text(content)
