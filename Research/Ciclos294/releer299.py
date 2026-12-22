"""Releer cambios y controles desde los MP4 sin usar la caché de perfiles."""

import json
from concurrent.futures import ProcessPoolExecutor

from metricas287 import read
from rutas282 import BUILD

from lector298 import analyze
from sello298 import ROOT, verify


def run(item):
    src, row = item
    observed = analyze(src)
    errors = []
    for model in ("244", "298"):
        tick = observed.get(model)
        assert bool(tick) == bool(row[model]), (src, model)
        if tick:
            for field in tick:
                errors.append(abs(tick[field] - row[model][field]))
    error = max(errors, default=0.0)
    assert error < 0.001, (src, error)
    return {"key": row["key"], "error": error, "via": observed["via"]}


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    verify()
    items = []
    for group in ("examen", "confirmacion", "frontera"):
        home = BUILD / "ciclos294"
        clips = home / group / "reto/clips"
        for i, r in enumerate(read(home / "resultados" / (group + ".json"))):
            if (
                i % 192 == 1
                or bool(r["298"]) != bool(r["244"])
                or (r["298"] and (i % 49 == 0 or r["T"] is None))
            ):
                items.append((clips / (r["key"] + ".mp4"), r))
    print(len(items), flush=True)
    with ProcessPoolExecutor(6) as pool:
        results = list(pool.map(run, items))
    verify()
    print(max(r["error"] for r in results))
    (ROOT / "Paridad299.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n"
    )
