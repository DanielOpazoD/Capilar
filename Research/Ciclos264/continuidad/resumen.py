"""Puntuar identidad con el denominador completo, incluidas abstenciones."""

import json, sys
import numpy as np


def one(rows):
    missing = rows[..., 0].astype(bool)
    result = dict(
        frames=missing.size, hidden=int(missing.sum()), visible=int((~missing).sum())
    )
    for k, name in enumerate(["direct", "bridge", "anchors"], 1):
        e = rows[..., k]
        found = np.isfinite(e)
        ok = found & ~missing & (e <= 0.05)
        bad = found & ~missing & (e > 0.05)
        false = found & missing
        recover = missing[..., 56] & ~missing[..., 57]
        first = np.argmax(
            np.concatenate([ok[..., 57:], np.ones_like(recover[..., None])], -1),
            axis=-1,
        )
        d = first[recover]
        result[name] = dict(
            ok=int(ok.sum()),
            bad=int(bad.sum()),
            gross=int((bad & (e > 0.3)).sum()),
            wrong=int(false.sum()),
            wrongHands=int(false.reshape(len(rows), -1).any(1).sum()),
            miss=int((~missing & ~found).sum()),
            reacquired=int((d < 64).sum()),
            never=int((d == 64).sum()),
            instant=int((d == 0).sum()),
            delayMedian=float(np.median(d[d < 64]) / 12) if (d < 64).any() else None,
        )
    return result


def score(rows):
    assert rows.ndim == 4 and rows.shape[1:] == (4, 121, 4)
    return dict(
        total=one(rows),
        **{
            k: one(rows[:, j : j + 1])
            for j, k in enumerate(("visible", "vecino", "guante", "ausencia"))
        },
        similar=one(rows[3::4]) if len(rows) >= 4 else None,
        unrelated=one(rows[np.arange(len(rows)) % 4 != 3]),
    )


if __name__ == "__main__":
    print(json.dumps(score(np.load(sys.argv[1])), indent=1, allow_nan=False))
