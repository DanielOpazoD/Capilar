"""¿Cambia el T90 de una misma escena al activar la adaptación local de la cámara?"""

import csv
import json
from collections import defaultdict

import numpy as np

from referencia625 import WORK


def samples(rows, cycle):
    raw, adjusted = f"luz{cycle}", f"tono{cycle}"
    by = defaultdict(dict)
    for row in rows:
        if row["serie"] not in (raw, adjusted) or row["caso"] != "llega":
            continue
        group = row["grupo"]
        items = by[row["serie"]]
        if group in items:
            raise ValueError("Más de una recuperación por familia de dos luces")
        items[group] = row
    if not by[raw] or set(by[raw]) != set(by[adjusted]):
        raise ValueError("Faltan escenas emparejadas")
    pairs = []
    for g, a in sorted(by[raw].items()):
        b = by[adjusted][g]
        if any(a[k] != b[k] for k in ("id", "grupo", "T90")):
            raise ValueError("Las exposiciones tienen distintas referencias")
        pairs.append((a, b))
    return pairs


def summary(pairs, candidate):
    def values(name):
        return np.array(
            [[float(r[name]) if r[name] else np.nan for r in pair] for pair in pairs]
        )

    a, b = values("621"), values(candidate)
    t = values("T90")
    common = np.isfinite(a).all(1) & np.isfinite(b).all(1)
    out = {"familias": len(pairs), "cuatroCifras": int(common.sum())}
    for k, arr in [("621", a), (candidate, b)]:
        keep = np.isfinite(arr)
        switch = keep[:, 0] ^ keep[:, 1]
        d = arr[common, 1] - arr[common, 0]
        out[k] = {
            "dosCifras": int(keep.all(1).sum()),
            "soloOrdinaria": int((switch & keep[:, 0]).sum()),
            "soloAdaptada": int((switch & keep[:, 1]).sum()),
            "dosAciertos": int((abs(arr - t) < 0.5).all(1).sum()),
            "cambioAbsoluto_s": float(abs(d).mean()) if len(d) else None,
            "cambioMedio_s": float(d.mean()) if len(d) else None,
            "p90CambioAbsoluto_s": float(np.quantile(abs(d), 0.9)) if len(d) else None,
        }
    if common.sum() >= 20:
        effect = abs(b[common, 1] - b[common, 0]) - abs(a[common, 1] - a[common, 0])
        rng = np.random.default_rng(629)
        draws = rng.choice(effect, (2000, len(effect))).mean(1)
        out["deltaCambioAbsoluto_s"] = [
            float(effect.mean()),
            *np.quantile(draws, [0.025, 0.975]).tolist(),
        ]
    return out


def run(cycle, work=WORK):
    with (work / f"Predicciones{cycle}.csv").open() as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        models = fields[fields.index("621") + 1 :]
        pairs = samples(reader, cycle)
    report = {m: summary(pairs, m) for m in models}
    (work / f"Estabilidad{cycle}.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    import sys

    for cycle in sys.argv[1:] or ["627", "629"]:
        run(cycle)
