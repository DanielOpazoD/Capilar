"""Estimar el sesgo con una pérdida robusta. Separación por bancos completos."""

from politica453 import features, base, reader, CLOCK
from datos452 import WORK, HERE
import numpy as np
import json
from metricas448 import mark


def fit(rows, penalty):
    rows = [
        r
        for r in rows
        if r["T"]
        and (r["448"] is None or r["448"]["side"] == -1)
        and r["valid"]
        and r["quality"] >= 0.1
        and r["opt"] is not None
        and r["new"]["cross"] > 0.6
        and r["new"]["late"] < 0.5
    ]
    x = np.array([features(r) for r in rows], float)
    assert np.isfinite(x).all()
    y = np.array([min(7.95, r["T"]) - base(r) for r in rows])
    c = x.mean(0)
    d = x.std(0).clip(0.001)
    a = np.column_stack((np.ones(len(rows)), np.clip((x - c) / d, -3, 3)))
    w = np.ones(len(rows))
    for _ in range(15):
        u = a.T * w
        beta = np.linalg.solve(
            u @ a + np.diag([0.01] + [penalty] * (a.shape[1] - 1)), u @ y
        )
        w = 0.4 / np.maximum(0.4, abs(y - a @ beta))
    return dict(
        n=len(rows),
        b=float(beta[0]),
        weights=beta[1:].tolist(),
        center=c.tolist(),
        scale=d.tolist(),
    )


def metrics(pairs):
    m = [mark(r, z) for r, z in pairs]
    pts = [a["error"] for a in m if a["point"]]
    return dict(
        points=len(pts),
        hits=sum(a["hit"] for a in m),
        mae=sum(pts) / len(pts) if pts else None,
        fp=sum(a["fp"] for a in m),
        wrong=sum(a["wrong"] for a in m),
        addedFP=sum(
            a["fp"] > mark(r, r["448"])["fp"]
            for (r, _), a in zip(pairs, m, strict=True)
        ),
    )


def cv(rows):
    out = {}
    for penalty in [10, 30, 100, 300]:
        models = {
            b: fit([r for r in rows if r["bank"] != b], penalty)
            for b in sorted(set(r["bank"] for r in rows))
        }
        for rate in [0, 0.5, 1]:
            pairs = [(r, reader(r, models[r["bank"]], adjust=rate)[0]) for r in rows]
            out[f"{penalty}_{rate}"] = [
                metrics(pairs),
                metrics([(r, z) for r, z in pairs if 6 <= (r["T"] or 0) < 8]),
            ]
    return out


if __name__ == "__main__":
    rows = json.loads((WORK / "dev.json").read_text())
    assert len(rows) == 2592
    res = cv(rows)
    for k, v in res.items():
        print(
            k,
            [
                (
                    z["points"],
                    z["hits"],
                    round(z["mae"], 4),
                    z["fp"],
                    z["addedFP"],
                    z["wrong"],
                )
                for z in v
            ],
        )
    print("448", metrics([(r, r["448"]) for r in rows]))

    def save(path, obj):
        path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")

    save(CLOCK, fit(rows, 100))
    ref = [(r, r["448"]) for r in rows]
    save(
        HERE / "Desarrollo453.json",
        dict(
            benchmark=metrics(ref),
            slow=metrics([(r, z) for r, z in ref if 6 <= (r["T"] or 0) < 8]),
            experiments=res,
        ),
    )
