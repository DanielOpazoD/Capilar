"""Verificar desde archivos todas las aperturas y una muestra de cada tipo de decisión."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from serie342 import init

from auditar370 import score
from banco366 import HERE, B
from explorar368 import output, read
from lector370 import analyze, verify
from perfiles366 import NEWNAMES, ready
from politica369 import MODES


def test(item):
    k, sha, out, tag, why = item
    path = B / f"clips/{k}.mp4"
    assert sha256(path.read_bytes()).hexdigest() == sha
    values, _, _ = analyze(path)
    error = 0.0
    for mode in MODES:
        a, b = values[mode], out[mode]
        assert bool(a) == bool(b), (k, mode)
        if a:
            assert a["side"] == b["side"] and (a["t"] is None) == (b["t"] is None)
            error = max(
                error, abs((a["t"] or 0) - (b["t"] or 0)), abs(a["at"] - b["at"])
            )
    assert error < 1.0e-4
    return {"key": k, "tag": tag, "error": error, "reason": why}


if __name__ == "__main__":
    verify()
    result = []
    with ProcessPoolExecutor(4, initializer=init) as pool:
        for tag in NEWNAMES:
            ready(output(tag))
            sample = []
            seen = set()
            rr = read(tag)
            for i, r in enumerate(rr):
                out, _, why = score(r)
                a, b = out["candidato"], out["base"]
                if (
                    (a and (not b or a["side"] != b["side"]))
                    or why not in seen
                    or i % 72 == 0
                    or (
                        tag == "examen"
                        and r["seed"] == 28601007
                        and r["light"] == "estable"
                    )
                ):
                    seen.add(why)
                    sample.append((r["key"], r["sha"], out, tag, why))
            result.extend(pool.map(test, sample))
            print(tag, len(result), flush=True)
    (HERE / "Paridad370.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    )
