"""Cuánto separa cada representación las dos trayectorias de la misma escena.

Solo diagnóstico. Es imposible hacer esta comparación con un único video.
"""

import json

import numpy as np
import torch
from evaluar299 import DEST, inputs_for
from plano296 import flatten
from red297 import ROOT, estimate
from rutas282 import read


def mimics(x):
    # Cambio local que no toca los testigos. El espectro desplaza G/R como la recuperación.
    out = x.copy()
    p = out[:, :, 14:66].reshape(len(x), 38, 13, 4)
    ramp = np.linspace(0, 1, 38) ** 2
    p[:, :, :5, :3] += ramp[None, :, None, None] * np.array([0.075, -0.075, 0])
    return out


def spatial(x):
    nodes = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    raw = nodes[:, :, :5, :3].mean(2)
    res = flatten(x)[0].mean(2)
    result = {}
    for k, r in [
        ("direct", raw),
        ("halo", raw - x[:, :, :3]),
        ("shaft", raw - x[:, :, 7:10]),
        ("plane", res),
    ]:
        rg = r[..., 0] - r[..., 1]
        result[k] = rg[:, -6:].mean(1) - rg[:, :3].mean(1)
    return result


def network(x):
    z = np.concatenate(
        [estimate(x[i : i + 96], range(8)) for i in range(0, len(x), 96)]
    )
    return z[:, :, 0].mean(1), np.median(z[:, :, 1], axis=1)


def analyze():
    torch.set_num_threads(1)
    blocks = []
    for k in ["examen", "confirmacion"]:
        a, _, path = inputs_for(k)
        x = a["profile"]
        features = spatial(x)
        features["net"], dates = network(x)
        probe, _ = network(mimics(x))
        rows = read(path.with_suffix(".json"))
        how = {r["key"]: r["via"] for r in read(DEST / (k + ".json"))}
        for p, n in zip(rows[::2], rows[1::2]):
            assert n["seed"] == p["seed"] and p["slot"] + 1 == n["slot"]
            assert p["T"] is not None and n["T"] is None
            i, j = p["index"], n["index"]
            if i is None or j is None:
                continue
            scores = {name: float(v[i] - v[j]) for name, v in features.items()}
            scores.update(
                plain=float(features["net"][j]),
                changed=float(probe[j]),
                positive=float(features["net"][i]),
                hidden=how[p["key"]] == "otros controles",
                error=abs(float(dates[i]) - p["T"]),
                changedPositive=float(probe[i]),
            )
            blocks.append((p["contrast"] == 1, scores))
    out = {}
    for name, base in [("base", True), ("high", False)]:
        data = [r for b, r in blocks if b == base]
        cols = {k: np.array([r[k] for r in data]) for k in data[0]}
        hidden = cols["hidden"] & (cols["positive"] > 0.95)
        out[name] = {
            "pairs": len(data),
            "order": {
                k: int((cols[k] > 0).sum())
                for k in ["direct", "halo", "shaft", "plane", "net"]
            },
            "controlsAbove95": int((cols["plain"] > 0.95).sum()),
            "withMimicAbove95": int((cols["changed"] > 0.95).sum()),
            "positivesAbove95": int((cols["positive"] > 0.95).sum()),
            "changedPositivesAbove95": int((cols["changedPositive"] > 0.95).sum()),
            "hiddenAbove95": int(hidden.sum()),
            "hiddenHits": int((hidden & (cols["error"] < 0.5)).sum()),
            "hiddenLarge": int((hidden & (cols["error"] >= 1)).sum()),
        }
    (ROOT / "Huella299.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(out)


if __name__ == "__main__":
    analyze()
