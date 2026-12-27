"""Localizar el efecto retrospectivo de la iluminación sobre el registro.

Diagnóstico exclusivo de laboratorio. La geometría compartida entre películas
emparejadas es una intervención artificial, inaccesible al lector individual.
"""

import numpy as np
from concurrent.futures import ProcessPoolExecutor
from datos192 import ROOT
import sys

sys.path.insert(0, str(ROOT / "banco"))
from prefijos import BANK, CLOSE, get, write

sys.path.pop(0)


def check(args):
    import torch
    import cv2
    import atlas80 as atlas
    from previo80 import engine
    from campo168 import extra

    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    a, b, frame = args
    close = CLOSE + a["onset"] <= frame / 30 + 1e-8
    files = [BANK / "reto" / "clips" / (r["key"] + ".mp4") for r in [a, b]]
    raw = []
    for r in [a, b]:
        with np.load(BANK / "raw" / (r["key"] + ".npz")) as f:
            raw.append(f["x"])
    t, x = atlas.decode(files[0])
    seg = atlas.segment(t, x)
    assert seg["start"] == a["onset"] == b["onset"]
    z, q = atlas.run(engine().tracker, x[seg["ids"]][None])
    p = atlas.points(t, x, seg, z[0], q[0])
    own = atlas.extract(files[0], seg, p)
    assert np.array_equal(own, raw[0])
    fixed = atlas.extract(files[1], seg, p)
    xx = extra(np.stack([*raw, fixed]))
    x0 = xx[0, close]
    full = [float(abs(x0 - xx[j, close]).max(initial=0)) for j in (1, 2)]
    return dict(
        left=a["key"],
        right=b["key"],
        windows=int(close.sum()),
        original=full[0],
        fixed=full[1],
    )


def main():
    rows = get(BANK / "registros.json")
    report = get(BANK / "intervencion.json")["details"]
    pairs = []
    for j, r in enumerate(report):
        for k, (left, right) in enumerate([(0, 2), (1, 3), (4, 6), (5, 7)]):
            a, b = rows[j * 8 + left], rows[j * 8 + right]
            if a["idx"] is None or b["idx"] is None or a["onset"] != b["onset"]:
                continue
            pairs.append((a, b, r["firstDifference"]["light"][k]))
    with ProcessPoolExecutor(4) as pool:
        data = []
        for row in pool.map(check, pairs):
            data.append(row)
            if len(data) % 48 == 0:
                print("pares", len(data), flush=True)
    ref = get(ROOT / "banco/Adelantos.json")["light"]
    result = dict(
        n=len(data),
        original=sum(v["original"] > 0 for v in data),
        fixed=sum(v["fixed"] > 0 for v in data),
    )
    assert (
        result["n"] == ref["aligned"]
        and result["original"] == ref["differentBeforePixels250"]
    )
    write(ROOT / "Origen.json", dict(summary=result, details=data))
    print(result)


if __name__ == "__main__":
    main()
