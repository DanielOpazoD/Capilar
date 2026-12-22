"""Estudio por cohortes de desarrollo. La 167 se reserva para los intervalos."""

import json

import numpy as np
from desarrollo315 import dev
from extraer314 import CACHE
from regla316 import decide
from rutas317 import development_paths

from senal321 import BUILD, KEEP, evidence


def data():
    a, e, w, r, h, _s, keep, dt, _, why = dev()
    prior = [
        dict(
            via=str(v),
            priorP=w["prob"][i],
            floor=e["floor"][i],
            **{k: r[k][i] for k in ["event", "large", "after", "miss"]},
        )
        for i, v in enumerate(why)
    ]
    obs = json.loads((CACHE / "sensores.json").read_text())
    baseline = decide(a, obs, prior)
    rows = []
    for i, ob in enumerate(obs):

        def event(key, t, i=i):
            return {"t90": float(t[i]), "onset": 0.0, "at": 9.9} if key[i] else None

        row = {
            "244": event(a["admitted"], a["t"]),
            "310": event(keep, dt),
            "316": event(baseline["keep"], baseline["date"]),
            "via": str(baseline["why"][i]),
            "prior": str(why[i]),
            "stable": bool(baseline["stable"][i]),
            "clear": bool(baseline["clear"][i]),
            **ob,
        }
        rows.append({k: row.get(k) for k in KEEP})
    path = BUILD / "dev320.json"
    if path.exists():
        features = json.loads(path.read_text())
    else:
        features = evidence(a["profile"], rows, development_paths(a, h))
        path.write_text(json.dumps(features, allow_nan=False))
    return rows, features, a["g"], a["target"], h


if __name__ == "__main__":
    rows, feat, group, y, h = data()
    inspect = np.where(
        np.isin(group, [149, 155, 161]) & np.array([bool(r) for r in feat])
    )[0]
    print("total", len(inspect))
    for i in inspect:
        prev = rows[i]
        q = feat[i]
        if prev["244"]:
            continue
        origin = (prev["316"] or prev["310"])["t90"]
        print(
            i,
            "base",
            round(origin, 2),
            "real",
            round(y[i], 2),
            "centro",
            q["status"],
            *[
                round(q[k], 3)
                for k in (
                    "expectedOld",
                    "advantage",
                    "date",
                    "sd",
                    "prob",
                    "floor",
                    "risk",
                    "score",
                    "guard",
                    "upper",
                    "response",
                    "variation",
                )
            ],
        )
    ids = [i for i in inspect if rows[i]["244"]]
    truth = y[ids]
    t = np.asarray([rows[i]["244"]["t90"] for i in ids])
    v = np.array([[feat[i][k] for i in ids] for k in ["date", "t0", "t1", "t2", "t3"]])
    for i in range(len(v)):
        for alpha in [0, 0.15, 0.35, 0.5, 1]:
            err = abs(truth - (t + alpha * np.clip(v[i] - t, -0.5, 0.5)))
            print(i, alpha, round(err.mean(), 4), sum(err < 0.5), sum(err >= 1))
