"""Contraste por escena y desenlace. Agrupar por mano para cada cambio de formato."""

import json
from collections import Counter

import numpy as np

from informe329 import DATES, FORMATS, ROOT, compare, datasets


def state(r, k):
    e, fp = compare(r, k)
    if fp:
        return "alarma"
    if e < 0.5:
        return "acierto"
    if e >= 0.5:
        return "error"
    return "silencio"


def pairs(rows):
    by = {}
    for r in rows:
        by.setdefault(r["sourceKey"], {})[r["format"]] = r
    assert len(by) == 192
    for z in by.values():
        assert set(z) == set(FORMATS)
        for field in ("T", "seed", "start", "arm", "glove"):
            assert len({r[field] for r in z.values()}) == 1
    return by


def effect(by, k, a, b):
    successes = []
    paired = []
    change = Counter()
    control = Counter()
    hands = set()
    for z in by.values():
        x, y = z[a], z[b]
        s, t = state(x, k), state(y, k)
        pair = s + " → " + t
        if x["T"] is None:
            control[pair] += 1
            continue
        assert x["seed"] not in hands
        hands.add(x["seed"])
        change[pair] += 1
        successes.append(
            [
                int(t == "acierto") - int(s == "acierto"),
                int(t in ("acierto", "error")) - int(s in ("acierto", "error")),
            ]
        )
        if s in ("acierto", "error") and t in ("acierto", "error"):
            paired.append([compare(v, k)[0] for v in (x, y)])
    assert len(hands) == 96
    rng = np.random.default_rng(328)
    sims = np.array(successes)[rng.integers(0, 96, (20000, 96))].mean(1)
    return {
        "positive": dict(change),
        "controls": dict(control),
        "nCommon": len(paired),
        "pairedMae": np.mean(paired, axis=0).tolist() if paired else [],
        "delta": np.mean(successes, 0).tolist(),
        "bootstrap95": np.quantile(sims, [0.025, 0.975], axis=0).T.tolist(),
    }


def main():
    data, _ = datasets()
    group = pairs(data["codec"])
    report = {k: {a: effect(group, k, "mp4", a) for a in FORMATS[1:]} for k in DATES}
    for k in DATES:
        print(k, report[k]["rgb"])
    (ROOT / "Efecto329.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
