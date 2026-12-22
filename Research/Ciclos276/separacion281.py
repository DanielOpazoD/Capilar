"""¿Se mantiene la diferencia entre alcanzar y detenerse al reconstruir el color?

Diagnóstico posterior. No se usa la otra película para producir ni modificar un T90.
"""

from metricas281 import ROOT, read
from comparar281 import groups
import json, numpy as np


def separation(rows, clips):
    index = {v["key"]: v for v in rows}
    matches = [(p, index[p["a"]["key"]], index[p["b"]["key"]]) for p in clips]
    # Una comparación estricta requiere una ventana observada y el mismo inicio estimado.
    aligned = [
        (p, a, b)
        for p, a, b in matches
        if "measured" in p["a"]
        and "measured" in p["b"]
        and abs(p["a"]["offset"]) < 1e-4
        and abs(p["b"]["offset"]) < 1e-4
    ]
    report = dict(
        pairs=len(matches),
        aligned=len(aligned),
        hands=len({p["hand"] for p, _, _ in aligned}),
    )
    if not aligned:
        return report
    colors = {}
    for field in ("signal", "original", "previous", "flat", "measured"):
        colors[field] = np.array(
            [
                [np.mean(p[k][field][-6:]) / 100 for k in ("a", "b")]
                for p, _, _ in aligned
            ]
        )
    colors["neural"] = np.array(
        [[100 * (1 - r["scores"][11]) for r in (a, b)] for _, a, b in aligned]
    )
    truth = colors["signal"]
    for k, data in colors.items():
        delta = data[:, 0] - data[:, 1]
        error = data - truth
        report[k] = dict(
            gap=float(np.median(delta)),
            mae=float(np.abs(error).mean()),
            trueHigher=int(sum(delta > 0)),
            tie=int(sum(delta == 0)),
            controlAt90=int(sum(data[:, 1] >= 90)),
            positiveAt90=int(sum(data[:, 0] >= 90)),
            common=int(sum((np.abs(error).min(1) > 2) & (error.prod(1) > 0))),
        )
    return report


def analyze():
    curves = read(ROOT / "Curvas.json")
    out = {}
    for j, rows in enumerate(groups()[:2]):
        clips = [p for p in curves if p["bank"] == j]
        out[["exam", "confirm"][j]] = {
            k: separation(rows, v)
            for k, v in dict(
                slow=clips,
                near=[p for p in clips if p["limit"] >= 89],
                glove=[p for p in clips if p["glove"]],
                bare=[p for p in clips if not p["glove"]],
            ).items()
        }
    target = ROOT / "Separacion.json"
    if not target.exists():
        target.write_text(json.dumps(out, allow_nan=False, indent=1) + "\n")
    assert read(target) == out
    for k, v in out.items():
        for key in ["slow", "near"]:
            s = v[key]
            print(
                k,
                key,
                s["aligned"],
                [
                    (k, round(r["gap"], 2), r["trueHigher"], r["common"])
                    for k, r in s.items()
                    if isinstance(r, dict)
                ],
            )


if __name__ == "__main__":
    analyze()
