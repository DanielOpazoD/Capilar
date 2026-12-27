"""Obtener la evidencia de la red auxiliar sin usar objetivos del simulador."""

import sys

import torch
from capas66 import save, sha

from bancos75 import HOME  # isort: skip
from base74 import DEV, read

from predecir75 import cached
from referencia75 import CACHE, get
from vigilancia75 import WEIGHTS, analyze


def watch(g):
    folder = HOME / "auxiliar"
    folder.mkdir(exist_ok=True)
    p = folder / (g + ".json")
    if not p.exists():
        if g not in DEV:
            from politica_b75 import verify

            verify()
        _, xs = get(g)
        out = analyze(xs)
        save(p, dict(model=sha(WEIGHTS), inputs=sha(CACHE / (g + ".json")), items=out))
    data = read(p)
    assert (
        sha(WEIGHTS) == data["model"] and sha(CACHE / (g + ".json")) == data["inputs"]
    )
    r = cached(g)
    for row in r:
        row["judge"] = data["items"][row["index"]] if row["d"] else None
    return r


if __name__ == "__main__":
    torch.set_num_threads(2)
    for g in sys.argv[1:] or DEV:
        print(g, len(watch(g)), flush=True)
