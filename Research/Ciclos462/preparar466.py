"""Genera entradas del lector de una sola toma y guarda aparte los datos del ensayo."""

import json
import sys
import numpy as np
from datos464 import WORK


def prepare(tag):
    import banco466
    from preparar448 import prior
    from inferir448 import predict
    from politica448 import reader

    rr = banco466.read(tag)
    z = banco466.profiles(tag)
    inp = banco466.inputs(tag)
    rows, obs = prior(z, inp, rr)
    for r, s, a in zip(rows, predict(obs), rr, strict=True):
        assert r["key"] == a["key"] and r["sha"] == a["sha"] and r["pair"] == a["pair"]
        r["net"] = s
        r["448"] = reader(r)[0]
    dest = WORK / ("466" + tag)
    np.save(dest, obs)
    dest.with_suffix(".json").write_text(
        json.dumps(rows, allow_nan=False, default=lambda x: x.item())
    )
    print(tag, len(rows), flush=True)


if __name__ == "__main__":
    from evaluar442 import worker_init
    from lector460 import verify

    worker_init()
    verify()
    for tag in sys.argv[1:]:
        prepare(tag)
