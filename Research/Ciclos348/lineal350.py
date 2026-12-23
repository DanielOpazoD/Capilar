"""Rama auxiliar que nunca decide la emisión ni el T90 del candidato principal."""

import numpy as np
from tejido343 import load, predicted

from banco348 import SETS, B
from forma349 import known, local, representation, scale
from perfiles349 import digest, group, ready


def transform(a):
    s, g, b, _ = local(a, predicted(a, known()), True)
    den, _, noise = scale(s)
    return representation(s, g, b, den, noise)


def corpus(tag):
    with np.load(B / ("lineal_" + tag + ".npz"), allow_pickle=False) as f:
        assert f["proof"].item() == digest(group(tag))
        return f["linear"]


if __name__ == "__main__":
    for tag in ("ajuste", "cal", "examen", "replica"):
        for s in SETS[tag]:
            ready(tag, B / f"meta/{s}.json")
        rr = group(tag)
        data = []
        for r in rr:
            j = B / "fotos" / (r["key"] + ".json")
            ready(tag, j)
            a = load(j, r["sha"])
            data.append(transform(a) if a else np.zeros((38, 33), "f"))
        dst = B / f"lineal_{tag}.npz"
        tmp = dst.with_suffix(".tmp.npz")
        np.savez(tmp, linear=np.stack(data), proof=digest(rr))
        tmp.replace(dst)
        print(tag, len(rr), flush=True)
