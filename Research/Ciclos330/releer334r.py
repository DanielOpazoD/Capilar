"""Relectura desde la película de todas las lecturas de réplica más controles."""

import json
from concurrent.futures import ProcessPoolExecutor

from entradas335 import BUILD
from lector334r import analyze, check
from respaldo334 import PARAM, ROOT, apply, rows


def run(r):
    src = BUILD / "replica/codec/reto/clips" / (r["key"] + ".mp4")
    observed = analyze(src)
    assert observed["side"] == r["side"], src
    assert bool(observed["334"]) == bool(r["334"]), src
    err = 0.0
    if r["334"]:
        err = max(abs(observed["334"][k] - val) for k, val in r["334"].items())
        assert err < 0.001, (src, err)
    return {
        "key": r["key"],
        "format": r["format"],
        "error": err,
        "read": bool(r["334"]),
    }


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    check()
    cfg = json.loads(PARAM.read_text())
    selected = [
        apply(r, cfg)
        for i, r in enumerate(rows("TomasReplica.csv"))
        if r["334"] or r["244"] or (i // 4) % 12 == 0 and not r["T"]
    ]
    print(len(selected), flush=True)
    with ProcessPoolExecutor(6) as pool:
        result = list(pool.map(run, selected))
    check()
    print(sum(r["read"] for r in result), max(r["error"] for r in result))
    (ROOT / "ParidadReplica.json").write_text(json.dumps(result, indent=2) + "\n")
