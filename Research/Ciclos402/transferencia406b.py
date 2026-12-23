"""Comparación emparejada del cambio de color antes de codificar y al decodificar.
Las diferencias RGB entre películas se usan solo para un diagnóstico del simulador.
"""

import json
from collections import defaultdict

import numpy as np

from banco406 import GROUPS
from original406b import HERE, SCRATCH


def transfer(r, kind):
    """Alinear la película de diferencias con los cambios originales sin filtrar."""
    scale = r["mean"]["rawRMS"] / r["image"]["rawRMS"]
    assert 0 <= scale <= 1.00001
    item = r[kind]
    # Si se reemplaza cada cuadro por la media temporal, proyectar de vuelta
    # sobre los originales sin promediar exige corregir la norma de referencia.
    ratio = 1.0 if kind == "image" else scale
    return np.array([item["gain"] * ratio**2, item["cosine"] * ratio])


def values(row):
    return np.r_[
        tuple(transfer(row[c], k) for c in ("18", "28") for k in ("image", "mean"))
    ]


def bootstrap(rows):
    """Cambios de media con remuestreo apareado de las 48 manos."""
    by = defaultdict(list)
    for r in rows:
        by[r["seed"]].append(values(r))
    parts = defaultdict(list)
    for s, x in by.items():
        assert len(x) == 4
        tag = next(k for k, v in GROUPS.items() if s in v)
        side = next(r["T"] >= 8 for r in rows if r["seed"] == s)
        parts[tag, side].append(np.mean(x, axis=0))
    assert len(parts) == 4
    rng = np.random.default_rng(406)
    samples = np.zeros((10000, 8))
    for part in parts.values():
        x = np.array(part)
        assert x.shape == (12, 8)
        samples += x[rng.integers(12, size=(10000, 12))].mean(axis=1) / 4
    mean = np.mean([values(r) for r in rows], axis=0)
    out = {}
    for name, i, j in [
        ("18MeanMinusImage", 2, 0),
        ("28MeanMinusImage", 6, 4),
        ("28Minus18Image", 4, 0),
        ("28Minus18Mean", 6, 2),
    ]:
        out[name] = {}
        for offset, metric in enumerate(("gain", "cosine")):
            a, b = i + offset, j + offset
            out[name][metric] = {
                "delta": float(mean[a] - mean[b]),
                "percentiles95": np.percentile(
                    samples[:, a] - samples[:, b], [2.5, 97.5]
                ).tolist(),
            }
    return out


def summarize(rows):
    z = np.stack([values(r) for r in rows]).reshape(-1, 2, 2, 2)
    out = {"n": len(rows), "hands": len({r["seed"] for r in rows})}
    for c, crf in enumerate(("18", "28")):
        delayed = [r[crf]["delay"] for r in rows if r[crf]["delay"] is not None]
        out[crf] = {
            "never": len(rows) - len(delayed),
            "medianDelayFramesConditional": float(np.median(delayed))
            if delayed
            else None,
            "identicalAtHalf": sum(r[crf]["sameThroughT90Half"] for r in rows),
        }
        for idx, kind in enumerate(("image", "mean")):
            x = z[:, c, idx]
            out[crf][kind] = {
                "meanGain": float(x[:, 0].mean()),
                "meanCosine": float(x[:, 1].mean()),
                "medianGain": float(np.median(x[:, 0])),
                "medianCosine": float(np.median(x[:, 1])),
                "nonPositiveGain": int((x[:, 0] <= 0).sum()),
            }
    return out


def main():
    pairs = json.loads((HERE / "Pixeles406b.json").read_text())["pairs"]
    by = {r["key"]: r for r in pairs}
    rows = []
    for group in GROUPS.values():
        for seed in group:
            rr = json.loads((SCRATCH / f"{seed}.json").read_text())
            assert len(rr) == 4 and all(r["seed"] == seed for r in rr)
            for r in rr:
                assert 0 <= r["firstRGB"] <= 300
                for c in ("18", "28"):
                    v = r[c]
                    p = by.pop(v["key"])
                    assert all(
                        p[k] == r[k]
                        for k in (
                            "T",
                            "limit",
                            "seed",
                            "family",
                            "light",
                            "motion",
                            "contrast",
                        )
                    )
                    assert p["control"] == v["control"] and p["crf"] == int(c)
                    diff = p["firstDifferentFrame"]
                    v["delay"] = diff - r["firstRGB"] if diff is not None else None
                    v["sameThroughT90Half"] = p["sameThroughT90Half"]
                    assert diff is None or diff >= r["firstRGB"]
                for k in ("mean", "image"):
                    assert (
                        r["18"][k]["rawRMS"] == r["28"][k]["rawRMS"]
                        and r["18"][k]["rawRMS"] > 0
                    )
                rows.append(r)
    assert not by and len(rows) == 192
    out = {
        "all": summarize(rows),
        "bootstrap": bootstrap(rows),
        "rawSameAtHalf": sum(r["firstRGB"] > round(r["T"] * 30) + 15 for r in rows),
        "pairs": rows,
    }
    for key in ("contrast", "family", "motion", "light", "limit"):
        out[key] = {
            str(k): summarize([r for r in rows if r[key] == k])
            for k in sorted({r[key] for r in rows})
        }
    (HERE / "Transferencia406b.json").write_text(
        json.dumps(out, allow_nan=False, indent=1) + "\n"
    )
    print(out["all"])


if __name__ == "__main__":
    main()
