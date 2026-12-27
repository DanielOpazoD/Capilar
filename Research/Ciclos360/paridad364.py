"""Repetir admisiones nuevas, cambios de categoría y una muestra de las demás decisiones."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from preparar355 import ready
from serie342 import init

from banco360 import HERE, B
from lector364 import analyze, verify
from metricas364 import MODES, read


def check(r):
    path = B / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    outputs, _, why = analyze(path)
    error = 0.0
    for k in MODES:
        v = outputs[k]
        assert bool(v) == bool(r[k + "_side"]), (r["key"], k)
        if v:
            assert v["side"] == int(r[k + "_side"])
            assert (v["t"] is None) == (not r[k + "_t"])
            for field in ("t", "at"):
                if v[field] is not None:
                    error = max(error, abs(v[field] - float(r[k + "_" + field])))
    assert error < 1e-4
    return {"key": r["key"], "reason": why, "error": error}


if __name__ == "__main__":
    verify()
    rows = []
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for name in ("Examen", "Replica", "Factor", "Estres"):
            ready(HERE / (name + "364.csv"))
            sample = []
            seen = set()
            for i, r in enumerate(read(name)):
                if (
                    i % 91 == 0
                    or r["reason"] not in seen
                    or (r["principal_side"] and not r["base_side"])
                ):
                    sample.append(r)
                    seen.add(r["reason"])
            rows.extend(pool.map(check, sample))
            print(name, len(rows), flush=True)
    verify()
    (HERE / "Paridad364.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False) + "\n"
    )
