"""Evaluación de confirmación sobre fuentes no usadas en el experimento inicial."""

import json

import numpy as np

from banco596 import HERE, WORK
from contraste600 import conservative, extra
from decision598 import combine, criterion, evidence
from evaluar599 import categories, contrasts, load, stats


def compare(name):
    rule = json.loads((HERE / "Criterio600R.json").read_text())
    assert all(rule[k] == v for k, v in criterion().items())
    rows, out = load(name, rule)
    if name == "segunda":
        t = np.load(WORK / f"{name}_588b.npy")
        out["c588b"] = np.where(t[:, 102] > 0, t[:, 103], np.nan)
    with (
        np.load(WORK / f"{name}.npz") as f,
        np.load(WORK / f"{name}_fis.npz") as optics,
    ):
        q = dict(optics)
        v = extra(f["x"], q)
    p = np.load(WORK / f"{name}_redes.npy")
    e = evidence(combine(p, rule["grupo"]), q)
    out["c600R"] = conservative(e, rule, v)
    valid = np.isfinite(out["c600R"])
    np.testing.assert_array_equal(out["c600R"][valid], out["c600"][valid])
    report = {
        key: stats(rows, t, out["c594"])
        for key, t in out.items()
        if key.startswith("c") or key == "estricto"
    }
    for key, s in report.items():
        m = s["llegadas"]
        print(
            name,
            key,
            m["aciertos"],
            m["cifras"],
            round(m["mae"] or 0, 3),
            s["fp"],
            s["anticipa"],
            s["bruto"],
            round(s["u2"], 1),
            flush=True,
        )

    def effect(base):
        return contrasts(rows, {**out, "c600": out["c600R"], "c594": out[base]})[
            "600-c594"
        ]

    return {
        "modelos": report,
        "600R_menos_600": effect("c600"),
        "600R_menos_estricto": effect("estricto"),
    }


def flips():
    rows, a = load("anillo", criterion())
    test, b = load("testigo", criterion())
    assert rows == test
    _, _, pos, _, _ = categories(rows)
    changes = {}
    for key in ("c594", "c600", "estricto"):
        x, y = a[key], b[key]
        same = pos & np.isfinite(x) & np.isfinite(y)
        size = abs(x[same] - y[same])
        changes[key] = {
            "cambioCifra": int((np.isfinite(x) != np.isfinite(y)).sum()),
            "comunes": int(same.sum()),
            "medianaAbs": float(np.median(size)) if same.any() else None,
            "p90Abs": float(np.percentile(size, 90)) if same.any() else None,
            "cambioSuperior05": int((size > 0.5).sum()),
        }
    return changes


if __name__ == "__main__":
    doc = {k: compare(k) for k in ("segunda", "alterna", "confirmacion")}
    doc["cambioTestigos"] = flips()
    (HERE / "Confirmacion600.json").write_text(
        json.dumps(doc, indent=2, allow_nan=False) + "\n"
    )
