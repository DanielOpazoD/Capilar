"""Diagnóstico numérico después de la confirmación. Sin nuevas etiquetas de ajuste."""

import numpy as np
from lector102 import (
    Reader,
    observations,
    scene,
    measure,
    from_video,
    prepare,
    motor,
    sense,
)
from campo102 import CACHE, ROOT, read, write


def check():
    path = ROOT / "r107"
    rows = read(path / "Lecturas.json")
    item = next(v for v in rows if v["key"] == "7bf0ead886e96a5410a04d24")
    key = item["key"]
    reader = Reader()
    row, full = sense(CACHE / "107" / item["arm"] / "clips" / f"{key}.mp4")
    with np.load(CACHE / "107/raw" / f"{key}.npz") as f:
        assert np.array_equal(full, f["x"])
    with np.load(CACHE / "107/perfiles.npz") as f:
        refX = f["x"][item["idx"]]
        refV = f["v"][item["idx"]]
    results = []
    for n, m in [
        (2, 1),
        (2, 2),
        (4, 4),
        (8, 8),
        (16, 16),
        (32, 32),
        (64, 64),
        (128, 128),
        (128, 1),
    ]:
        group = [
            dict(idx=i, prior=row["event"], onset=float(row["seg"]["start"]))
            for i in range(n)
        ]
        rr, x, v = prepare(group, *from_video(group, np.repeat(full[None], n, axis=0)))
        rr, x, v = rr[:m], x[:m], v[:m]
        out, _ = measure(rr, x, v, reader.nets, True)
        for r in rr:
            r.update(origin=r["base"], anchor=r["event"])
        a = observations(rr, scene(x, out, v), v, x)
        answer = motor.run(85, a)[0][0]
        report = dict(
            batch82=n,
            batch83=m,
            maxDeltaX=float(abs(refX - a.x[0]).max()),
            maxDeltaV=float(abs(refV - v[0]).max()),
            origin=rr[0]["base"],
            intermediate=rr[0]["event"],
            answer=answer,
        )
        results.append(report)
        print(
            n,
            m,
            report["maxDeltaX"],
            report["maxDeltaV"],
            rr[0]["event"],
            answer,
            flush=True,
        )
    write(
        path / "Estabilidad.json",
        dict(key=key, reference=item["event"], batches=results),
    )


if __name__ == "__main__":
    check()
