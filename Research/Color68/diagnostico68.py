"""Localizar las condiciones que impiden rescates sin modificar ningún criterio ni emitir decisiones."""

from collections import Counter

import numpy as np
from relevo67 import read

from banco68 import HERE, OUT, ROOT, TEST, save
from decisiones68 import POLICY, apply, ready, scores, time
from replica68 import REPS


def inspect(keys, kind):
    seen, first, all_bad = Counter(), Counter(), Counter()
    cfg = read(POLICY)["rule"]
    for k in keys:
        evidence = read(ROOT / f"{k}-evidencia.json")["trials"]
        for row, trial in zip(read(ROOT / f"{k}-lecturas.json"), evidence, strict=True):
            assert row["key"] == trial["key"]
            if row["case"] != kind:
                continue
            seen["total"] += 1
            if row["base"]["seconds"] is not None:
                seen["before"] += 1
                continue
            v = trial["votes"]
            seen["eligible"] += 1
            if not all(ready(a) for a in v):
                first["input"] += 1
                continue
            ts = [time(a, cfg) for a in v]
            seen["available"] += 1
            checks = dict(
                window=max(a["at"] for a in v) - v[0]["start"] <= 9.97,
                span=bool(np.ptp(ts) <= 0.5),
                time=min(ts) >= 1.0 and max(ts) <= 9.08,
                spread=all(a["spread"] <= cfg["spread"] for a in v),
                diff=all(abs(a["diff"]) <= cfg["diff"] for a in v),
                end=all(a["end"] <= cfg["end"] for a in v),
                local=all(a["local"] <= cfg["local"] for a in v),
                minimum=all(a["minimum"] >= cfg["minimum"] for a in v),
                previous=all(a["previous"] >= cfg["previous"] for a in v),
                agree=all(a["agree"] >= cfg["agree"] for a in v),
                witness=all(a["prob"] >= cfg["conf"] for a in v),
                score=all(scores(a)[cfg["method"]] > cfg["above"] for a in v),
            )
            failed = [c for c, ok in checks.items() if not ok]
            assert (not failed) == (apply(None, v, cfg) is not None) == row["new"]
            all_bad.update(failed)
            first[failed[0] if failed else "passed"] += 1
    assert seen["eligible"] == sum(first.values())
    return dict(counts=dict(seen), first=dict(first), overlapping=dict(all_bad))


if __name__ == "__main__":
    result = {
        study: {kind: inspect(keys, kind) for kind in ("lento", "corto", "gemelo", "detenido")}
        for study, keys in (("primary", TEST), ("replica", REPS))
    }
    save(HERE / "Barreras.json", result)
    save(OUT / "Barreras.json", result)
    print(result["primary"]["lento"], result["replica"]["lento"])
