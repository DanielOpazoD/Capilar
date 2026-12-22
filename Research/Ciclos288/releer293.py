"""Paridad del lector de MP4 con las decisiones por matriz."""

import json
from concurrent.futures import ProcessPoolExecutor

from metricas287 import compare, read
from rutas282 import BUILD

from lector292 import analyze
from sello292 import ROOT, verify


def run(item):
    src, row = item
    observed = analyze(src)
    errors = []
    for model in ("244", "286", "292"):
        tick = observed.get(model)
        assert bool(tick) == bool(row[model]), (src, model)
        if tick:
            for field in tick:
                errors.append(abs(tick[field] - row[model][field]))
    error = max(errors, default=0.0)
    assert error < 0.001, (src, error)
    return {"key": row["key"], "error": error, "via": observed["via"]}


if __name__ == "__main__":
    verify()
    items = []
    for group in ("examen", "confirmacion"):
        clips = BUILD / "ciclos288" / group / "reto/clips"
        for i, r in enumerate(read(ROOT / "lecturas" / (group + ".json"))):
            if (
                i % 192 == 1
                or compare(r, "292")[0] >= 0.5
                or bool(r["292"]) != bool(r["244"])
                or bool(r["292"]) != bool(r["286"])
            ):
                items.append((clips / (r["key"] + ".mp4"), r))
    for r in read(ROOT / "lecturas/Lestres.json"):
        if r["seed"] == 20300060 and r["slot"] in (4, 5):
            items.append(
                (BUILD / "ciclos270/banco/estres/reto/clips" / (r["key"] + ".mp4"), r)
            )
    print(len(items), flush=True)
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(run, items))
    verify()
    print(max(r["error"] for r in results))
    (ROOT / "Paridad293.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n"
    )
