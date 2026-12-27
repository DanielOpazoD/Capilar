"""Paridad de la revisión en la primera confirmación, con muestreo fijo por mano."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from datos483 import WORK, HERE


def one(r):
    from lector484r import analyze
    from cuadros390 import reuse

    path = WORK / "banco/clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    with reuse():
        v = analyze(path)
    assert v["reason"] == r["revision"] and v["primaryReason"] == r["reason"]
    delta = 0.0
    for k, m in [("T90", "484R"), ("primary", "484"), ("prior", "478R")]:
        a, b = v[k], r[m]
        assert bool(a) == bool(b) and (not a or a["side"] == b["side"])
        if a:
            delta = max(
                delta, abs(a["at"] - b["at"]), abs((a["t"] or 0) - (b["t"] or 0))
            )
    return dict(key=r["key"], T90=v["T90"], reason=v["reason"], error=delta)


if __name__ == "__main__":
    rows = list(map(json.loads, (HERE / "Extra484.jsonl").read_text().splitlines()))
    keys = [r for i, r in enumerate(rows) if i < 9 or (i % 9 < 3 and i < 36)]
    for r in [r for r in rows if r["478R"] != r["484R"]][:6]:
        if r not in keys:
            keys.append(r)
    with ProcessPoolExecutor(2) as ex:
        results = list(ex.map(one, keys))
    assert max(r["error"] for r in results) < 1e-4
    (HERE / "Paridad484R.json").write_text(
        json.dumps(
            dict(tested=len(keys), cases=results),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )
