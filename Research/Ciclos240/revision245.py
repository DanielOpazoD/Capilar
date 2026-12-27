"""Diagnóstico posterior. Mantiene intactos pesos, admisiones, tiempos y probabilidades originales."""

import json, sys
from collections import Counter
import numpy as np
from comparar245 import sets
from metricas245 import compare, ROOT, read


def detail(groups):
    from rutas240 import T
    from lector244 import batch
    from sello244 import verify

    verify()
    d = {}
    for k, rows in groups.items():
        ix = [
            i
            for i, r in enumerate(rows)
            if any(compare(r, j)[1] for j in ("232", "238", "acuerdo", "244"))
        ]
        if not ix:
            continue
        path = T / "entradas" / k
        m = read(path.with_suffix(".json"))
        j = [m[i]["index"] for i in ix]
        with np.load(path.with_suffix(".npz")) as z:
            a = {n: z[n][j] for n in z if n[:2] not in ("v_", "p_")}
            v = {n[2:]: z[n][j] for n in z if n.startswith("v_")}
            p = {n[2:]: z[n][j] for n in z if n.startswith("p_")}
        results = batch(a, v, p)
        for i, out in zip(ix, results):
            r = rows[i]
            assert r["key"] == m[i]["key"] and bool(r["244"]) == bool(out["244"])
            d[r["key"]] = dict(
                group=k,
                seed=r["seed"],
                via=out["via"],
                support=out["apoyos"],
                margin=out["margen"],
                p=out["riesgos"],
                sensitivity=out["sensibilidad"],
            )
    verify()
    return d


def check(rows, ref):
    p = np.array([[r["riesgos"][k] for k in (0, 2)] for r in rows])
    end = np.array([ref[r["key"]] for r in rows])
    yes = np.array([r["T"] is not None for r in rows])
    target = np.column_stack(
        [yes, yes & (abs(end[:, 0]) <= 0.05) & (end[:, 1] <= 0.02)]
    )
    # Proyección isotónica solo de diagnóstico. La recuperación terminal exige un cruce anterior.
    q = p.copy()
    bad = p[:, 0] < p[:, 1]
    q[bad] = p[bad].mean(axis=1, keepdims=True)
    error = (q - target) ** 2
    assert (q[:, 0] >= q[:, 1]).all() and (
        error.sum(1) <= ((p - target) ** 2).sum(1) + 1e-8
    ).all()
    return dict(
        n=len(rows),
        inversions=int(bad.sum()),
        brierBefore=((p - target) ** 2).mean(0).tolist(),
        brierAfter=error.mean(0).tolist(),
    )


def audit(main, history, fp):
    tracked = [r for r in main if "riesgos" in r]
    shared = [r for r in main if r["244"] and r["238"]]
    ref = read(ROOT / "Terminal245.json")
    new = [r for r in main if r["244"] and not r["232"]]
    old = [
        r
        for r in history
        if any(compare(r, j)[1] for j in ("232", "238", "acuerdo", "244"))
    ]
    assert len(old) == len(fp)
    return dict(
        coherence=check(tracked, ref),
        emitted=check([r for r in tracked if r["244"]], ref),
        gainedHands=len({r["seed"] for r in new}),
        sameClockMax=max(
            abs(r["244"]["t90"] - r["232"]["t90"])
            for r in main
            if r["244"] and r["232"]
        ),
        shared238=dict(
            n=len(shared),
            hits238only=sum(
                compare(r, "238")[0] < 0.5 <= compare(r, "244")[0] for r in shared
            ),
            hits244only=sum(
                compare(r, "244")[0] < 0.5 <= compare(r, "238")[0] for r in shared
            ),
        ),
        slowMissing=dict(
            Counter(r["via"] for r in main if 6 <= (r["T"] or 0) < 8 and not r["244"])
        ),
        oldErrors=[
            {
                **fp[r["key"]],
                "key": r["key"],
                "prior": [
                    j for j in ("232", "238", "acuerdo", "244") if compare(r, j)[1]
                ],
                "t": r["244"]["t90"] if r["244"] else None,
            }
            for r in old
        ],
        costs=[
            dict(
                minimum=k,
                lost=sum(r["apoyos"] < k for r in tracked if r["244"]),
                hitsLost=sum(
                    r["apoyos"] < k and compare(r, "244")[0] < 0.5
                    for r in tracked
                    if r["244"]
                ),
                removedOld=sum(fp[r["key"]]["support"] < k for r in old if r["244"]),
            )
            for k in (1, 2, 3)
        ],
    )


if __name__ == "__main__":
    a, g, h = sets()
    path = ROOT / "Controles245.json"
    if "--extraer" in sys.argv:
        d = detail(g)
        with path.open("x") as f:
            json.dump(d, f, indent=1, ensure_ascii=False)
            f.write("\n")
    v = audit(a, h, read(path))
    out = ROOT / "Revision245.json"
    if not out.exists():
        out.write_text(
            json.dumps(v, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(out) == v
    print(v)
