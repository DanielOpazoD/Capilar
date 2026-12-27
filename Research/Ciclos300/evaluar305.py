"""No abrir la tabla de fechas e identidades antes de ejecutar el lector."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
from archivo305 import DEST, NEW, OLD, cached, inputs_for
from lector304 import batch, missing
from rutas282 import BUILD, read
from sello304 import verify


def save(k, rows):
    verify()
    target = DEST / (k + ".json")
    tmp = target.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(rows, allow_nan=False, ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )
    tmp.replace(target)
    return k, len(rows)


def run(k):
    torch.set_num_threads(1)
    verify()
    a, video, source = inputs_for(k)
    results = batch(a, video, cached(k, a, video) if k in OLD else None)
    if k in NEW:
        import lector298

        other = lector298.batch(a, video)
        meta = {r["key"]: r for r in read(source.parents[1] / "banco/estres/reto.json")}
    rows = read(source.with_suffix(".json"))
    seen = []
    for r in rows:
        i = r.pop("index")
        result = results[i] if i is not None else missing()
        if i is not None:
            seen.append(i)
        assert bool(r["244"]) == bool(result["244"]), (k, i)
        if r["244"]:
            assert abs(r["244"]["t90"] - result["244"]["t90"]) < 1e-5, (k, i)
        if k in NEW:
            m = meta[r["key"]]
            assert m["T"] == r["T"] and m["seed"] == r["seed"] and m["exposure81"] == 1
            r.update(
                glove=m["glove"],
                arm=m["arm90"],
                camera=m["camera81"],
                ceiling=m["ceiling"],
                sha=m["sha"],
                **{"298": other[i]["298"] if i is not None else None},
            )
        r.update(result)
    assert sorted(seen) == list(range(len(results)))
    return save(k, rows)


def probes(fresh):
    CACHE = BUILD / ("ciclos300" if fresh else "ciclos294") / "optica"

    torch.set_num_threads(1)
    verify()
    out = []
    import lector298

    locked = {
        (r["key"], r["arm"]): r
        for r in read(BUILD / "ciclos294/resultados/copias.json")
    }
    for mode in (
        ("neutral", "warm", "cool", "spot")
        if fresh
        else ("local", "ramp", "neutral", "moving", "placebo")
    ):
        files = sorted(CACHE.glob("*-" + mode + ".npz"))
        assert len(files) == 96
        lookup = {}
        records = []
        for f in files:
            with np.load(f, allow_pickle=False) as z:
                if z.files:
                    lookup[f] = len(records)
                    records.append(dict(z))
        a = {k: np.concatenate([r[k] for r in records]) for k in records[0]}
        raw_data = a.pop("raw")
        results = batch(a, raw_data)
        other = lector298.batch(a, raw_data)
        source = read(
            DEST
            / (
                "examen.json"
                if fresh
                else "examen299.json"
                if mode in ("moving", "placebo")
                else "Restres.json"
            )
        )
        labels = {r["key"]: r for r in source}
        for f in files:
            key = f.stem.split("-")[0]
            original = labels[key]
            result = results[lookup[f]] if f in lookup else missing()
            result["298"] = other[lookup[f]]["298"] if f in lookup else None
            if not fresh:
                for v in ("244", "298"):
                    assert bool(locked[key, mode][v]) == bool(result[v])
            out.append(
                dict(
                    key=key,
                    seed=original["seed"],
                    bank=original["bank"],
                    arm=mode,
                    T=original["T"],
                    start=original["start"],
                    original=original["304"],
                    **result,
                )
            )
    return save("copias" if fresh else "copias299", out)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    DEST.mkdir(exist_ok=True)
    if sys.argv[1] in ("copias", "copias299"):
        print(*probes(sys.argv[1] == "copias"))
    else:
        names = OLD if sys.argv[1] == "archivo" else sys.argv[1:]
        with ProcessPoolExecutor(min(len(names), 3)) as pool:
            for result in pool.map(run, names):
                print(*result, flush=True)
