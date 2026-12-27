"""Auditar el par que originó las dos cifras de la segunda réplica."""

import hashlib
import json

import cv2 as cv
import numpy as np

from camara558 import bank
from nuevos562 import R  # noqa: F401
from paneles558 import HERE


def run():
    e = dict(np.load(HERE / "ExamenR562.npz", allow_pickle=False))
    i = np.flatnonzero(np.isfinite(e["pred"]))
    assert (
        len(i) == 2
        and e["seed"][i[0]] == e["seed"][i[1]]
        and not np.isfinite(e["predR"][i]).any()
    )
    seed = int(e["seed"][i[0]])
    rows = json.loads((bank(seed) / f"meta/{seed}.json").read_text())
    a, b = [next(r for r in rows if r["key"] == e["id"][j]) for j in i]
    assert (
        a["crf"] == b["crf"] == 0 and a["case"] == "llega" and b["case"] == "detenida"
    )
    n = round(a["start"] * 30)
    p, q = [
        cv.VideoCapture(
            str(bank(seed) / "clips" / (r["key"] + ".mp4")),
            cv.CAP_FFMPEG,
            [cv.CAP_PROP_N_THREADS, 1],
        )
        for r in [a, b]
    ]
    xh, yh = hashlib.sha256(), hashlib.sha256()
    first = None
    try:
        for j in range(n + 301):
            xok, x = p.read()
            yok, y = q.read()
            assert xok and yok
            if j <= n + 240:
                xh.update(x.tobytes())
                yh.update(y.tobytes())
            if first is None and not np.array_equal(x, y):
                first = j
    finally:
        p.release()
        q.release()
    assert xh.digest() == yh.digest() and first > n + 240
    out = dict(
        semilla=seed,
        cuadrosComparados=n + 241,
        sha256BGR=[xh.hexdigest(), yh.hexdigest()],
        primerCuadroDistinto=first,
        desdeRetirada=(first - n) / 30,
        estado8=a["recovery"][240],
        llega=a["T"],
        detenida=b["limit"],
        pred562=e["pred"][i].tolist(),
        pred562R=[None, None],
    )
    (HERE / "Par562.json").write_text(json.dumps(out, indent=2) + "\n")
    print(first, out["desdeRetirada"])


if __name__ == "__main__":
    run()
