"""Lectura secundaria de las votaciones. No interviene en ninguna decisión."""

import numpy as np
from evidencia102 import sigmoid


def optical(rows, out, bank):
    score = sigmoid(out[0]).mean(1)
    valid = [r for r in rows if r["idx"] is not None]
    label = np.array([bool(r["T"]) for r in valid])
    ids = {(r["seed"], r["slot"]): r["idx"] for r in valid}
    pairs = {
        "principal": [(3, 9), (3, 8), (2, 3), (2, 9)],
        "deriva": [(0, 2), (1, 3), (0, 1), (2, 3)],
        "reto": [(0, 2), (1, 3), (0, 4), (0, 6)],
        "anterior": [(3, 9), (2, 9)],
    }
    result = {}
    for i, j in pairs[bank]:
        idx = np.array(
            [(k, ids[s, j]) for (s, q), k in ids.items() if q == i and (s, j) in ids]
        )
        a, b = score[idx[:, 0], -1], score[idx[:, 1], -1]
        result[f"{i}-{j}"] = dict(
            n=len(idx),
            higherFirst=int((a > b).sum()),
            meanDelta=float((b - a).mean()),
            absChange=float(abs(b - a).mean()),
            up=int(((a <= 0.5) & (b > 0.5)).sum()),
            down=int(((a > 0.5) & (b <= 0.5)).sum()),
        )
    return dict(
        pairs=result,
        positives=int(label.sum()),
        controls=int((~label).sum()),
        brier=float(((score[:, -1] - label) ** 2).mean()),
        positiveVote=int((score[label, -1] > 0.5).sum()),
        falseVote=int((score[~label, -1] > 0.5).sum()),
    )


def rejection(rows, a, out, p, module):
    ev = module.candidates(a, out)
    t, band, q, ok, risk = module.table(ev, p["models"])
    positive = np.array([bool(r["T"]) for r in rows if r["idx"] is not None])
    old = np.array([b is not None for b in a.anchor])
    eligible = ev[-1]
    allowed = q > np.array(p["cuts"])[band]
    return {
        key: dict(
            total=int(mask.sum()),
            withheldBy85=int((mask & ~old).sum()),
            passSignal=int((mask & ~old & eligible).sum()),
            passRisk=int((mask & ~old & ok).sum()),
            passScore=int((mask & ~old & ok & allowed).sum()),
        )
        for key, mask in [("positive", positive), ("control", ~positive)]
    }
