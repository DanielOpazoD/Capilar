"""Análisis emparejado por familia. Las referencias se leen aquí, tras fijar las decisiones."""

import csv
import json
from collections import Counter

import numpy as np

from observacion576 import HERE, WORK

STAGES = [
    ["calibra", "desarrollo"],
    ["examen", "adverso", "nativo", "movimiento"],
    ["replica", "dificil", "cuadros", "giros", "relieve"],
]
METHODS = [
    "c573",
    "c573g",
    "c574",
    "red8",
    "red10",
    "c578",
    "c579",
    "solo10",
    "c580",
    "c581",
    "inicio582",
    "c582",
]


def mean(x):
    return float(np.mean(x)) if len(x) else None


def compare(rows, z):
    group = np.asarray([r["grupo"] for r in rows])
    y = np.array([r["verdad"] or 0 for r in rows])
    pos = y > 0
    kind = np.asarray([r["caso"] for r in rows])
    after = kind == "pendiente"
    neg = ~(pos | after)
    assert not (pos & after).any()
    assert len({r["id"] for r in rows}) == len(rows)
    assert len(y) == len(z["c580"])
    for start, final in [("c579", "c580"), ("inicio582", "c582")]:
        mask = np.isfinite(z[start])
        np.testing.assert_array_equal(z[start][mask], z[final][mask])
        v = z[final][np.isfinite(z[final])]
        assert ((v > 0) & (v <= 8)).all()
    baseline = z["c574"]
    a = np.isfinite(baseline)
    old = pos & (abs(baseline - y) < 0.5)
    bands = {
        "todos": pos,
        "hasta3": (y < 3) & pos,
        "3a6": (y >= 3) & (y < 6),
        "6a8": y >= 6,
        "6a75": (y >= 6) & (y < 7.5),
        "75a8": y >= 7.5,
    }
    for field in ("reposo", "luz", "sensor", "trayectoria", "variante", "causa"):
        if field in rows[0]:
            values = np.array([r[field] for r in rows])
            for v in np.unique(values):
                bands[field + "_" + str(v)] = pos & (values == v)
    groups, ids = np.unique(group, return_inverse=True)
    rng = np.random.default_rng(582)
    boot = rng.integers(len(groups), size=(3000, len(groups)))
    count = np.bincount(ids, weights=pos)[boot].sum(1)
    by_method = {}
    for method in METHODS:
        d = z[method]
        emit = np.isfinite(d)
        e = d - y
        ok = pos & (abs(e) < 0.5)
        stats = {}
        for key, band in bands.items():
            valid = band & emit
            stats[key] = {
                "total": int(band.sum()),
                "cifras": int(valid.sum()),
                "aciertos": int((band & ok).sum()),
                "mae": mean(abs(e[valid])),
                "sesgo": mean(e[valid]),
            }
        selected = (y >= 7.5) & emit
        late = y[selected]
        permutation = None
        if len(late) > 1:
            # Comparador que conoce la banda. Diagnóstico descriptivo de resolución intrabanda.
            permutation = mean(
                abs(d[selected] - rng.permuted(np.tile(late, (500, 1)), axis=1))
            )
        fp = neg & emit
        improvements = np.bincount(ids, weights=ok.astype(float) - old)[boot].sum(1)
        common = pos & emit & a
        by_method[method] = {
            "bandas": stats,
            "fp": int(fp.sum()),
            "nuevos": int((fp & ~a).sum()),
            "anticipados": int((emit & after).sum()),
            "anticipadosNuevos": int((emit & after & ~a).sum()),
            "ganados": int((ok & ~old).sum()),
            "perdidos": int((old & ~ok).sum()),
            "comunes": int(common.sum()),
            "maeComun": mean(abs(e[common])),
            "mae574Comun": mean(abs(baseline[common] - y[common])),
            "tipos": dict(Counter(kind[fp].tolist())),
            "constante775": mean(abs(late - 7.75)),
            "permutada": permutation,
            "mejoraPuntos95": np.percentile(
                100 * improvements / count, [2.5, 97.5]
            ).tolist(),
        }
    # Para estudiar mecanismos, incluir errores también donde el lector se abstendría.
    internal = {
        k: mean(abs(z[k][pos] - y[pos])[np.isfinite(z[k][pos])])
        for k in [
            "base8",
            "base10",
            "adaptada8",
            "adaptada10",
            "neuronal8",
            "neuronal10",
            "ajuste8",
            "ajuste10",
        ]
    }
    reasons = {}
    for method, f in [("c574", "motivo574"), ("c580", "motivo10"), ("c582", "causa10")]:
        reasons[method] = dict(
            Counter(z[f][pos & ~np.isfinite(z[method])].tolist()).most_common()
        )
    return {
        "total": len(rows),
        "familias": len(groups),
        "controles": int(neg.sum()),
        "pendientes": int(after.sum()),
        "llegadas": int(pos.sum()),
        "metodos": by_method,
        "rechazos": reasons,
        "internos": internal,
    }


def value(v):
    if isinstance(v, (float, np.floating)):
        return round(float(v), 8) if np.isfinite(v) else ""
    return v


def main():
    out = {}
    with (HERE / "Tomas582.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        fixed = [
            "id",
            "grupo",
            "caso",
            "verdad",
            "reposo",
            "luz",
            "desfase",
            "variante",
            "trayectoria",
            "sensor",
            "causa",
        ]
        columns = None
        for stage, names in enumerate(STAGES):
            for name in names:
                z = {}
                for tag in ("decisiones", "segunda"):
                    with np.load(WORK / f"{name}_{tag}.npz") as data:
                        z.update(dict(data))
                rows = json.loads((WORK / f"{name}_y.json").read_text())
                if columns is None:
                    columns = list(z)
                    writer.writerow(["fase", "banco"] + fixed + columns)
                for i, row in enumerate(rows):
                    writer.writerow(
                        [stage, name]
                        + [value(row.get(k)) for k in fixed]
                        + [value(z[k][i]) for k in columns]
                    )
                out[name] = compare(rows, z)
                print(
                    name,
                    *[
                        str(
                            (
                                v["bandas"]["todos"]["aciertos"],
                                v["fp"],
                                v["anticipados"],
                            )
                        )
                        for k, v in out[name]["metodos"].items()
                        if k in ["c574", "c580", "c582"]
                    ],
                    flush=True,
                )
    (HERE / "Resultados582.json").write_text(
        json.dumps(out, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
