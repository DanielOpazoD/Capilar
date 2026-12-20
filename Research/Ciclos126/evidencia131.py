"""Comparación de la información en cada rama sin alterar el umbral ni la decisión."""

import numpy as np
from bancos126 import read, write, ROOT, load_np, folder
from evidencia108 import sigmoid


def stress():
    rows = read(ROOT / "r131/LecturasEstres.json")
    w = load_np(folder("estres131") / "128.npz")
    assert all(r["idx"] == i for i, r in enumerate(rows))
    pos = np.array([r["idx"] for r in rows if r["T"] is not None])
    index = {(r["seed"], r["slot"]): r["idx"] for r in rows}
    neg = np.array([index[(rows[i]["seed"], rows[i]["slot"] + 1)] for i in pos])
    assert len(pos) == len(neg) == 384 and all(rows[i]["T"] is None for i in neg)
    time = np.array([rows[i]["T"] for i in pos])
    condition = np.array([rows[i]["slot"] // 2 for i in pos])
    families = w["exists"]
    scores = {f"family{j}": sigmoid(families[:, j]) for j in range(4)}
    scores.update(
        consensus=np.array([r["diagnostic"]["consensus"] for r in rows]),
        exists=sigmoid(families).mean(1),
        rank=np.array([r["diagnostic"]["score"] for r in rows]),
        margin=np.array([r["diagnostic"]["margin"] for r in rows]),
    )
    estimates = {f"family{j}": w["refined"][:, j] for j in range(4)}
    estimates.update(
        refined=w["refined"].mean(1),
        direct=w["direct"].mean(1),
        condition=w["condition"].mean(1),
        old=np.array([r["secondary"]["potentialOld"] for r in rows]),
        chosen=np.array([r["secondary"]["potential"] for r in rows]),
    )

    def one(selected):
        left, right = pos[selected], neg[selected]
        out = dict(n=len(left), ranking={}, timing={})
        for k, s in scores.items():
            delta = s[left] - s[right]
            # Un máximo sin falsos a posteriori sólo se usa como diagnóstico.
            out["ranking"][k] = dict(
                better=int((delta > 0).sum()),
                tie=int((delta == 0).sum()),
                meanGap=float(delta.mean()),
                aboveWorstTwin=int((s[left] > s[right].max()).sum()),
            )
        for k, t in estimates.items():
            err = t[left] - time[selected]
            out["timing"][k] = dict(
                bias=float(err.mean()),
                mae=float(abs(err).mean()),
                hit=int((abs(err) < 0.5).sum()),
                large=int((abs(err) >= 1).sum()),
            )
        for name in ["base", "prev", "event"]:
            both = np.array(
                [[rows[i][name] is not None for i in pair] for pair in zip(left, right)]
            )
            out[name] = dict(
                onlyTrue=int((both[:, 0] & ~both[:, 1]).sum()),
                both=int(both.all(1).sum()),
                onlyFalse=int((~both[:, 0] & both[:, 1]).sum()),
                neither=int((~both.any(1)).sum()),
            )
        return out

    return dict(
        total=one(time > 0),
        lighting=[one(condition == i) for i in range(4)],
        bands=[one((time >= lo) & (time < lo + 0.5)) for lo in [6.0, 6.5, 7.0, 7.5]],
    )


if __name__ == "__main__":
    write(ROOT / "r131/Evidencia.json", stress())
