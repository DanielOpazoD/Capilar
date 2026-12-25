"""Análisis emparejado posterior al cierre. Un remuestreo conserva la familia completa."""

import csv
import json
from collections import Counter

import numpy as np

from banco584 import HERE, WORK
from pruebas587 import BANKS

MODELS = ["c582", "rgb", "una", "dos", "espacio", "fisica", "c587", "sinBrillo", "c588"]


def avg(arr):
    return float(np.mean(arr)) if len(arr) else None


def audit(rows, z):
    groups, ids = np.unique([r["grupo"] for r in rows], return_inverse=True)
    rng = np.random.default_rng(588)
    boot = rng.integers(len(groups), size=(3000, len(groups)))

    def sample(q):
        return np.bincount(ids, weights=q)[boot].sum(1)

    y = np.array([r["verdad"] or 0 for r in rows])
    kind = np.array([r["caso"] for r in rows])
    arrival = y > 0
    late = kind == "pendiente"
    neg = ~(arrival | late)
    exact = kind == "copia"
    assert len(y) == len(z["c588"]) and not (late & arrival).any()
    counts = sample(arrival)
    baseline = z["c582"]
    has = np.isfinite(baseline)
    before = arrival & (abs(baseline - y) < 0.5)
    methods = {}
    for name in MODELS:
        v = z[name]
        has_new = np.isfinite(v)
        assert np.all((v[has_new] > 0) & (v[has_new] <= 8))
        good = arrival & (abs(v - y) < 0.5)
        fp = neg & has_new
        both = arrival & has_new & has
        bands = {}
        for k, mask in {
            "todos": arrival,
            "rapido": arrival & (y < 3),
            "medio": (y >= 3) & (y < 6),
            "lento": y >= 6,
            "borde": y >= 7.5,
        }.items():
            take = mask & has_new
            bands[k] = {
                "total": int(mask.sum()),
                "cifras": int(take.sum()),
                "aciertos": int((good & mask).sum()),
                "mae": avg(abs(v - y)[take]),
                "sesgo": avg((v - y)[take]),
                "maximo": float(abs(v - y)[take].max()) if take.any() else None,
            }
        dif = 100 * sample(good.astype(float) - before) / counts
        methods[name] = {
            "bandas": bands,
            "fp": int(fp.sum()),
            "nuevos": int((fp & ~has).sum()),
            "copias": int((fp & exact).sum()),
            "tipos": dict(Counter(kind[fp].tolist())),
            "anticipa": int((late & has_new).sum()),
            "anticipaNuevas": int((late & has_new & ~has).sum()),
            "ganados": int((good & ~before).sum()),
            "perdidos": int((before & ~good).sum()),
            "ambos": int(both.sum()),
            "maeComun": avg(abs(v - y)[both]),
            "mae582Comun": avg(abs(baseline - y)[both]),
            "diferenciaPuntos95": np.percentile(dif, [2.5, 97.5]).tolist(),
        }
    reasons = Counter(z["motivo"][arrival & ~np.isfinite(z["c588"])].tolist())
    return {
        "total": len(y),
        "llegadas": int(arrival.sum()),
        "familias": len(groups),
        "controles": int(neg.sum()),
        "pendientes": int(late.sum()),
        "copias": int(exact.sum()),
        "modelos": methods,
        "rechazos": dict(reasons.most_common()),
        "causas": dict(Counter(kind.tolist())),
    }


def val(v):
    if isinstance(v, (float, np.floating)):
        return float(v) if np.isfinite(v) else ""
    return v


def run():
    full = {}
    with (HERE / "Tomas588.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        labels = ["id", "grupo", "caso", "verdad", "reposo"]
        for i, name in enumerate(BANKS):
            rows = json.loads((WORK / f"{name}_y.json").read_text())
            z = {
                **np.load(WORK / f"{name}_base.npz"),
                **np.load(WORK / f"{name}_decision.npz"),
            }
            full[name] = audit(rows, z)
            if not i:
                keys = list(z)
                writer.writerow(["banco", "fase"] + labels + keys)
            for j, item in enumerate(rows):
                writer.writerow(
                    [name, "ajuste" if i < 2 else "prueba"]
                    + [item.get(k) for k in labels]
                    + [val(z[k][j]) for k in keys]
                )
            print(
                name,
                *[
                    (
                        v["bandas"]["todos"]["aciertos"],
                        v["fp"],
                        v["nuevos"],
                        v["anticipa"],
                    )
                    for k, v in full[name]["modelos"].items()
                    if k in ("c582", "fisica", "c587", "c588")
                ],
                flush=True,
            )
    (HERE / "Resultados588.json").write_text(
        json.dumps(full, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    run()
