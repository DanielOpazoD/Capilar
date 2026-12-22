"""Entrada de prueba por toma sin simular metadatos dentro del lector."""

import json
import sys

import numpy as np
from lector316 import batch as previous

from archivo333 import DIR, SERIES, fingerprint, load, records
from entradas335 import BUILD, fresh, init
from lector334 import complete, missing, summarize
from sello334 import verify
from senal331 import optical

TARGET = BUILD / "resultados"
FRESH = ("frontera", "codec", "reto")


def read(path):
    return json.loads(path.read_text())


def associate(rows, ids, records):
    assert sorted(i for i in ids if i >= 0) == list(range(len(records)))
    result = []
    for r, i in zip(rows, ids, strict=True):
        rec = missing() if i < 0 else records[i]
        if "244" in r:
            assert bool(r["244"]) == bool(rec["244"])
        out = {
            k: r.get(k)
            for k in (
                "key",
                "seed",
                "T",
                "start",
                "arm",
                "format",
                "glove",
                "sourceKey",
                "ceiling",
                "slot",
                "contrast",
                "crf",
                "moment",
                "stop",
                "virtual",
            )
        }
        result.append({**out, **rec})
    return result


def challenge():
    path = BUILD / "reto"
    rows = read(path / "manifiesto.json")
    assert len(rows) == 192
    index = []
    prior = []
    arrays = []
    for r in rows:
        with np.load(path / "entradas" / (r["key"] + ".npz"), allow_pickle=False) as f:
            assert f["sha"].item() == r["sha"]
            if "profile" not in f.files:
                index.append(-1)
                continue
            index.append(len(prior))
            prior.append(json.loads(f["prior"].item()))
            arrays.append(optical(f))
    a = {k: np.concatenate([r[k] for r in arrays]) for k in arrays[0]}
    return associate(rows, index, complete(a, prior))


def current(name):
    if name == "reto":
        return challenge()
    if name == "codec":
        path = BUILD / "codec/entradas/Aestres.npz"
        with np.load(path, allow_pickle=False) as f:
            a = optical(f)
        rows = read(path.with_suffix(".json"))
        assert len(rows) == 384
        prior = [None] * len(a["profile"])
        for r in rows:
            if r["index"] is not None:
                prior[r["index"]] = {k: r[k] for k in ("244", "316")}
    else:
        a, paths, raw, rows = fresh(name)
        prior = previous(a, raw, paths, cache=True)
        meta = {m["key"]: m for m in read(BUILD / name / "reto.json")}
        for r in rows:
            m = meta[r["key"]]
            assert m["seed"] == r["seed"] and m["T"] == r["T"]
            r.update(
                glove=m["glove"],
                arm=m["arm90"],
                format="mp4",
                crf=m["crf"],
                ceiling=m["ceiling"],
                moment=m["schedule90"]["cameraStart"],
            )
    ids = [r["index"] if r["index"] is not None else -1 for r in rows]
    return associate(rows, ids, complete(a, prior))


def archive(name):
    rows, ids, z = load(name)
    prev = [None] * len(z["t"])
    for r, i in zip(rows, ids, strict=True):
        if i >= 0:
            prev[i] = {k: r[k] for k in ("244", "316", "328")}
    return associate(rows, ids, summarize(z, prev))


def export(name, rows):
    target = TARGET / (name + ".json")
    tmp = target.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(rows, separators=(",", ":"), allow_nan=False, ensure_ascii=False)
        + "\n"
    )
    tmp.replace(target)
    print(name, len(rows), flush=True)


def label(k):
    return k + "329" if k in SERIES else k


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    verify()
    init()
    TARGET.mkdir(exist_ok=True)
    for name in sys.argv[1:]:
        if name == "archivo":
            assert (DIR / "version").read_text() == fingerprint()
            for s in records():
                export(label(s), archive(s))
        elif name in FRESH:
            export(name, current(name))
        else:
            raise ValueError(name)
    verify()
