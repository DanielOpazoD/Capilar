"""Caché de entradas sin etiquetas. El comparador histórico conserva su transformación."""

import json
import sys
import time
from hashlib import sha256

import banco348
import numpy as np
from forma349 import known, local, view
from perfiles349 import group
from tejido343 import load, predicted

from banco354 import SETS, B, records

LEGACY = banco348.B
TAGS = (
    "previo",
    "prevcal",
    "archivo",
    "ensayo",
    "original",
    "plana",
    "regresion",
    "adicional",
)
PREV = {
    "previo": "ajuste",
    "prevcal": "cal",
    "ensayo": "examen",
    "original": "replica",
    "archivo": "desarrollo",
    "regresion": "regresion",
    "adicional": "adicional",
}


def ready(path):
    deadline = time.monotonic() + 4100
    while not path.is_file():
        if time.monotonic() > deadline:
            raise TimeoutError(path)
        time.sleep(1)


def rows(tag):
    if tag in SETS:
        for seed in SETS[tag]:
            ready(B / f"meta/{seed}.json")
        return records(tag)
    if tag == "plana":
        return [
            r
            for path in sorted((LEGACY / "sinrampa/meta").glob("*.json"))
            for r in json.loads(path.read_text())
        ]
    return group(PREV[tag])


def folder(tag):
    if tag in SETS:
        return B
    if tag == "plana":
        return LEGACY / "sinrampa"
    if tag in ("archivo", "regresion", "adicional"):
        return B.parent / "ciclos342"
    return LEGACY


def digest(rr):
    return sha256("".join(r["key"] + r["sha"] for r in rr).encode()).hexdigest()


def raw(a):
    q = view(a)
    _, g, b, _ = local(a, predicted(a, known()))
    q.update(ref=a["w"], confidence=a["q"], g=g, b=b)
    return q


def combine(observations):
    template = next(q for q in observations if q is not None)
    return dict(
        valid=np.array([q is not None for q in observations]),
        **{
            k: np.array(
                [q[k] if q is not None else np.zeros_like(t) for q in observations],
                dtype="f",
            )
            for k, t in template.items()
        },
    )


def capture(tag):
    rr = rows(tag)
    p = folder(tag) / "fotos"
    stack = []
    for r in rr:
        path = p / (r["key"] + ".json")
        ready(path)
        a = load(path, r["sha"])
        stack.append(raw(a) if a is not None else None)
    x = combine(stack)
    path = B / (tag + ".npz")
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, **x, proof=digest(rr))
    tmp.replace(path)
    print(tag, len(rr), int(x["valid"].sum()), flush=True)


def read(tag):
    rr = rows(tag)
    path = B / (tag + ".npz")
    ready(path)
    with np.load(path, allow_pickle=False) as f:
        assert f["proof"].item() == digest(rr)
        return rr, {k: f[k] for k in f.files if k != "proof"}


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        capture(tag)
