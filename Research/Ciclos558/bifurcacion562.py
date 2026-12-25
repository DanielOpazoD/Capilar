"""Primera diferencia de píxeles entre recuperación y detención con la misma cámara."""

import json
from concurrent.futures import ProcessPoolExecutor

import cv2 as cv
import numpy as np

from camara558 import bank
from nuevos562 import R  # noqa: F401
from paneles558 import HERE


def first(s):
    rows = json.loads((bank(s) / f"meta/{s}.json").read_text())

    def read(a, b):
        assert a["case"] == "llega" and b["case"] == "detenida" and a["crf"] == b["crf"]
        assert a["start"] == b["start"]
        release = round(30 * a["start"])
        p, q = [
            cv.VideoCapture(
                str(bank(s) / "clips" / (r["key"] + ".mp4")),
                cv.CAP_FFMPEG,
                [cv.CAP_PROP_N_THREADS, 1],
            )
            for r in (a, b)
        ]
        try:
            for j in range(release + 301):
                ok, u = p.read()
                good, v = q.read()
                assert ok and good
                if not np.array_equal(u, v):
                    return j - release
        finally:
            p.release()
            q.release()
        return 301

    return [read(rows[j], rows[j + 3]) for j in range(3)]


def run():
    data = []
    for f in ["Examen562.npz", "ExamenR562.npz"]:
        with np.load(HERE / f, allow_pickle=False) as d:
            data.append(
                {
                    k: d[k]
                    for k in [
                        "seed",
                        "case",
                        "crf",
                        "cut",
                        "y",
                        "estimate",
                        "score",
                        "confirmation",
                        "pred",
                        "visible",
                        "group",
                    ]
                }
            )
    d = {k: np.concatenate([v[k] for v in data]) for k in data[0]}
    seeds = np.unique(d["seed"])
    with ProcessPoolExecutor(5) as pool:
        delta = np.array(list(pool.map(first, map(int, seeds))))
    assert delta.shape == (200, 3)
    out = {}
    for j, q in enumerate([0, 18, 28]):
        a = delta[:, j]
        print(q, np.percentile(a, [0, 10, 50, 90, 100]))
        for cut in [6, 7, 8]:
            i = np.flatnonzero(
                (d["crf"] == q) & (d["cut"] == cut) & (d["case"] == "llega")
            )
            u = i + 3
            assert (
                np.array_equal(d["seed"][i], d["seed"][u])
                and (d["case"][u] == "detenida").all()
                and (d["crf"][u] == q).all()
            )
            delay = a[np.searchsorted(seeds, d["seed"][i])]
            same = delay > round(cut * 30)
            assert len(np.unique(d["seed"][i])) == len(i)
            scene = (d["y"][i] >= 6) & d["visible"][i]

            def stats(mask):
                def diff(k):
                    return d[k][i[mask]] - d[k][u[mask]]

                p = diff("estimate")
                score = diff("score")
                local = diff("confirmation")
                return dict(
                    pares=int(mask.sum()),
                    maxDiferenciaT=float(np.max(abs(p), initial=0)),
                    diferenciaT=int((abs(p) > 1e-5).sum()),
                    diferenciaConfianza=int((abs(score) > 1e-5).sum()),
                    diferenciaLocal=int((abs(local) > 1e-5).sum()),
                    mayorLocal=int((local > 1e-5).sum()),
                    mayorConfianza=int((score > 1e-5).sum()),
                    decisionesDistintas=int(
                        (
                            np.isfinite(d["pred"][i[mask]])
                            != np.isfinite(d["pred"][u[mask]])
                        ).sum()
                    ),
                )

            out[f"{q}-{cut}"] = dict(
                total=len(i),
                identicos=stats(same),
                lentos=stats(scene),
                sinDiferenciaAlCruce=int(
                    (scene & (delay > np.rint(d["y"][i] * 30))).sum()
                ),
                lentosIdenticos=stats(scene & same),
                pendientesIdenticos=stats((~d["visible"][i]) & same),
            )
    (HERE / "Pares562.json").write_text(
        json.dumps(
            dict(
                porCorte=out,
                cuadroRelativo={
                    str(s): list(map(int, r)) for s, r in zip(seeds, delta, strict=True)
                },
            ),
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )
    print(out["0-8"])


if __name__ == "__main__":
    run()
