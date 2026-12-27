"""Distinguir la invariancia del reloj de la del extractor retrospectivo."""

import numpy as np
from campo102 import ROOT, CACHE, profiles, path, read, write
from evidencia102 import AXIS


def inspect(k):
    rows, x, v, legacy = profiles(k)
    groups = {}
    for r in rows:
        if r["idx"] is not None:
            groups.setdefault(r["seed"], {})[r["slot"]] = r
    measures = []
    for seed, hand in groups.items():
        if not {3, 9} <= set(hand):
            continue
        a, b = hand[3], hand[9]
        meta = read(path(k) / b["arm"] / f"{seed}.json")[9]
        assert b["key"] == meta["key"] and meta["paired82"] == a["key"]
        onset = max(a["onset"], b["onset"])
        cutoff = meta["firstDifference82"] / 30 - onset
        ix = np.flatnonzero(AXIS + 0.125 <= cutoff + 1e-7)
        if len(ix) == 0:
            continue
        A, B = x[a["idx"], ix], x[b["idx"], ix]
        delta = np.abs(A - B)
        current = delta[:, np.r_[0:96, 133:178]]
        measures.append(
            dict(
                hand=seed,
                cut=cutoff,
                n=len(ix),
                shift=abs(a["onset"] - b["onset"]),
                peak=float(current.max()),
                mean=float(current.mean()),
                old=float(delta[:, 96:133].max()),
                changedWindows=int((current.max(1) > 0).sum()),
            )
        )
    s = dict(
        pairs=len(measures),
        changed=sum(r["peak"] > 0 for r in measures),
        legacyChanged=sum(r["old"] > 0 for r in measures),
        shifted=sum(r["shift"] > 0 for r in measures),
        maxDiff=max(r["peak"] for r in measures),
        meanDiff=float(np.mean([r["mean"] for r in measures])),
    )
    return dict(summary=s, measures=measures)


if __name__ == "__main__":
    data = inspect(101)
    write(ROOT / "Prefijos101.json", data)
    print(data["summary"])
    print([d for d in data["measures"] if d["hand"] == 4305038])
