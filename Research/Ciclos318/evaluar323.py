"""Medir 323 sin etiquetas y reutilizar el lector previo verificado para el archivo."""

import json
import sys

from evaluar317 import RESULTS as PRIOR
from evaluar317 import archive as history
from extraer314 import COPIES, FRESH, historical, init, sources

from entradas323 import BUILD, fresh
from lector322 import batch, complete, missing
from sello322 import verify

RESULTS = BUILD / "resultados"


def read(path):
    return json.loads(path.read_text())


def archive():
    return [*history(), *(k + "317" for k in FRESH)]


def associate(rows, records):
    used = []
    for r in rows:
        i = r.pop("index")
        z = records[i] if i is not None else missing()
        if i is not None:
            used.append(i)
        assert bool(z["244"]) == bool(r["244"])
        if r["244"]:
            assert abs(z["244"]["t90"] - r["244"]["t90"]) < 1e-5
        r.update(z)
    assert sorted(used) == list(range(len(records)))
    return rows


def current(name):
    a, paths, raw, rows = fresh(name)
    results = batch(a, raw, paths, cache=True)
    metadata = {m["key"]: m for m in read(BUILD / name / "reto.json")}
    for r in rows:
        m = metadata[r["key"]]
        assert m["seed"] == r["seed"] and m["T"] == r["T"] and m["exposure81"] == 1
        r.update(
            arm=m["arm90"],
            camera=m["camera81"],
            glove=m["glove"],
            ceiling=m["ceiling"],
            moment=m["schedule90"]["cameraStart"],
            crf=m["crf"],
        )
    return associate(rows, results)


def historical_series(name):
    label = name.removesuffix("317")
    a, paths = sources(label)
    if label in FRESH:
        src = PRIOR.parent / "lectura" / label / "entradas/Aestres.json"
    else:
        _, _, p = historical(label)
        src = p.with_suffix(".json")
    rows = read(src)
    old = read(PRIOR / (label + ".json"))
    assert len(old) == len(rows)
    idx = [None] * len(paths)
    for item, prev in zip(rows, old, strict=True):
        assert all(prev[k] == item[k] for k in ("key", "seed", "T"))
        i = item["index"]
        for k in ("arm", "glove", "camera", "ceiling", "moment"):
            item[k] = prev.get(k)
        if i is not None:
            idx[i] = prev
        else:
            assert not any(prev[k] for k in ("244", "310", "316"))
    return associate(rows, complete(a["profile"], paths, idx))


def copies(name):
    from copias317 import path_for
    from evaluar311 import load_probes

    items = read(PRIOR / (name + ".json"))
    by = {(r["key"], r["arm"]): r for r in items}
    assert len(items) == len(by)
    seen = set()
    for mode, files, index, a, raw in load_probes(
        "copias" if name == "copias311" else name
    ):
        ordered = sorted(index, key=index.get)
        keys = [p.stem.split("-")[0] for p in ordered]
        paths = [path_for(name, key, mode) for key in keys]
        records = complete(a["profile"], paths, [by[k, mode] for k in keys])
        for p in files:
            uid = (p.stem.split("-")[0], mode)
            row = by[uid]
            z = records[index[p]] if p in index else missing()
            assert all(z[k] == row[k] for k in ("244", "310", "316"))
            row.update(z)
            seen.add(uid)
    assert seen == set(by)
    return items


def run(k):
    verify()
    rows = (
        current(k) if k in FRESH else copies(k) if k in COPIES else historical_series(k)
    )
    verify()
    path = RESULTS / (k + ".json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(rows, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    )
    tmp.replace(path)
    print(k, len(rows), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    init()
    RESULTS.mkdir(parents=True, exist_ok=True)
    for arg in sys.argv[1:]:
        for k in (
            archive() if arg == "archivo" else COPIES if arg == "copias" else [arg]
        ):
            run(k)
