"""Video individual de confirmación frente a sus datos del lote."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from datos476 import HERE, WORK
from verificar478 import read


def check(row):
    from cuadros390 import reuse
    from lector478r import analyze

    path = WORK / "banco/clips" / (row["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == row["sha"]
    with reuse():
        out = analyze(path)
    results = {}
    for m, k in [("472R", "prior"), ("478", "original"), ("478R", "T90")]:
        a, b = row[m], out[k]
        assert bool(a) == bool(b)
        if a:
            assert a["side"] == b["side"]
            error = max(abs((a[t] or 0) - (b[t] or 0)) for t in ("at", "t"))
            assert error < 1e-4
            results[m] = error
    assert out["reason"] == row["revision"]
    return dict(key=row["key"], sha=row["sha"], error=results, reason=out["reason"])


if __name__ == "__main__":
    rows = read("Extra478.jsonl")
    selected = [
        r
        for r in rows
        if r["478R"] != r["472R"]
        or (r["478R"] and (r["478R"]["side"] == 1 or not r["T"]))
    ]
    selected.extend([r for r in rows if r["478R"] and r["478R"]["side"] == -1][:3])
    with ProcessPoolExecutor(3) as pool:
        result = list(pool.map(check, selected))
    (HERE / "Paridad478R.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )
    print(len(result))
