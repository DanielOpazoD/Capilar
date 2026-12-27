"""Releer cambios y controles desde los MP4 sin usar la caché de perfiles."""

import json
from concurrent.futures import ProcessPoolExecutor

from metricas287 import read
from rutas282 import BUILD

from lector322 import analyze
from sello322 import ROOT, verify


def run(item):
    src, row = item
    observed = analyze(src)
    errors = []
    for model in ("244", "310", "316", "322"):
        tick = observed.get(model)
        assert bool(tick) == bool(row[model]), (src, model)
        if tick:
            for field in tick:
                errors.append(abs(tick[field] - row[model][field]))
    if row["322"]:
        assert observed["route"] == row["route"] and observed["track"] == row["track"]
    error = max(errors, default=0.0)
    assert error < 0.001, (src, error)
    return {
        "key": row["key"],
        "error": error,
        "via": observed["route"],
        "track": observed["track"],
    }


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    verify()
    items = []
    import sys

    for group in sys.argv[1:] or ("examen", "confirmacion", "frontera"):
        home = BUILD / "ciclos318"
        clips = home / group / "reto/clips"
        for i, r in enumerate(read(home / "resultados" / (group + ".json"))):
            if (
                i % 192 == 1
                or bool(r["322"]) != bool(r["244"])
                or (
                    r["322"]
                    and (
                        i % 67 == 0
                        or r["T"] is None
                        or r["322"]["at"] + 1e-7 < r["start"] + r["T"]
                    )
                )
                or (r["route"] == "ajuste" and i % 11 == 0)
            ):
                items.append((clips / (r["key"] + ".mp4"), r))
    print(len(items), flush=True)
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(run, items))
    verify()
    print(max(r["error"] for r in results))
    target = (
        (ROOT / "Paridad323.json")
        if not sys.argv[1:]
        else home / ("paridad-" + sys.argv[1] + ".json")
    )
    target.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
