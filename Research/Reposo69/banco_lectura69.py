"""Evaluación fuera de línea. Solo se usa la identidad del archivo para asociar la verdad al final."""

import json
import sys

import numpy as np
import torch
from capas66 import save, sha

from banco69 import HERE, ROOT
from inferir69 import load, predict
from muestras69 import groups


def read(p):
    return json.loads(p.read_text())


def compute(name, models):
    folder, ids = groups(name)
    dst = ROOT / "puntos" / name
    info = read(dst / "index.json")
    assert info["code"] == sha(HERE / "reposo69.py")
    tests = info["tests"]
    out = []
    for i in range(0, len(ids), 5):
        parts = []
        for seed in ids[i : i + 5]:
            with np.load(dst / f"{seed}.npz", allow_pickle=False) as f:
                parts.append(dict(f))
        a = {k: np.concatenate([v[k] for v in parts]) for k in parts[0]}
        ans = predict(models, {k: v.reshape(-1, *v.shape[2:]) for k, v in a.items()})
        for q in range(0, len(ans), len(tests)):
            p = info["rows"][len(out)]
            row = dict(key=p["key"])
            for method, y in zip(tests, ans[q : q + len(tests)], strict=True):
                row[method] = (
                    dict(
                        **y,
                        start=p["start"],
                        stable=p["stable"],
                        delta=p["delta"],
                        support=p["support"],
                    )
                    if p[method] == "ok"
                    else None
                )
            out.append(row)
    assert len(out) == len(info["rows"])
    save(ROOT / (name + "-votos.json"), out)
    print(name, "votos", len(out), flush=True)


def rows(name):
    folder, _ = groups(name)
    meta = read(folder.with_suffix(".json"))
    prev = folder.parent / (folder.name + "-previo.json")
    base = read(prev) if prev.exists() else [dict(key=r["key"], event=None) for r in meta]
    votes = read(ROOT / (name + "-votos.json"))
    for r, b, v in zip(meta, base, votes, strict=True):
        assert r["key"] == b["key"] == v["key"]
        yield r, b["event"], v


if __name__ == "__main__":
    torch.set_num_threads(4)
    models = load()
    for name in sys.argv[1:]:
        if name not in ("ajuste", "limites", "piloto", "entrena", "verifica"):
            from decision69 import checked

            checked()
        compute(name, models)
