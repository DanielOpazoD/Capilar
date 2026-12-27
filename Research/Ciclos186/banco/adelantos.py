"""Auditoría de primeras diferencias en los 66 canales a 250 y 125 ms.

Los tiempos de cierre excluyen el fotograma en el límite derecho. Los datos
de intervención solo intervienen aquí y nunca se exportan al lector.
"""

import numpy as np
from prefijos import HERE, BANK, CLOSE, get, write

MATRIX = BANK.parents[1] / "ventanas/191.npz"
EPS = 1.0e-8
CLOSE125 = 0.625 + 0.125 * np.arange(75)
AXES = {
    "perfusion": ((0, 1), (2, 3), (4, 5), (6, 7)),
    "light": ((0, 2), (1, 3), (4, 6), (5, 7)),
    "camera": ((0, 4), (1, 5), (2, 6), (3, 7)),
}


def first(t, y, threshold=0):
    idx = np.flatnonzero(y > threshold)
    return float(t[idx[0]]) if idx.size else np.inf


def early(time, pixel):
    return bool(np.isfinite(time) and time <= pixel + EPS)


def observation(a, b, pixel, origin, threshold=0):
    assert a.shape == b.shape == (75, 66)
    t = origin + CLOSE125
    delta = np.max(abs(a - b), axis=1)
    old = first(t[::2], delta[::2], threshold)
    dense = first(t, delta, threshold)
    assert dense <= old
    # Ignorar cierres prematuros para calcular también el primer cambio posterior.
    after = np.where(t > pixel + EPS, delta, 0.0)
    return dict(
        postOld=first(t[::2], after[::2], threshold),
        postDense=first(t, after, threshold),
        old=old,
        dense=dense,
        pixel=pixel,
        prematureOld=early(old, pixel),
        prematureDense=early(dense, pixel),
        # Diferencia máxima donde aún no se ve ninguna diferencia de píxel.
        preMax=float(np.max(delta[t <= pixel + EPS], initial=0.0)),
    )


def summarize(items, label):
    aligned = [r for r in items if r["aligned"]]
    assert aligned
    finite = [r for r in aligned if np.isfinite(r["old"])]
    result = dict(
        pairs=len(items),
        aligned=len(aligned),
        missing=sum(r["missing"] for r in items),
        differentOrigins=sum(not r["missing"] and not r["aligned"] for r in items),
        samePixelsThroughout=sum(int(not np.isfinite(r["pixel"])) for r in aligned),
        differentBeforePixels250=sum(r["prematureOld"] for r in aligned),
        differentBeforePixels125=sum(r["prematureDense"] for r in aligned),
        exactlyAtBoundary125=sum(
            r["prematureDense"] and abs(r["dense"] - r["pixel"]) <= EPS for r in aligned
        ),
        earlierThanBoundary125=sum(
            r["prematureDense"] and r["dense"] < r["pixel"] - EPS for r in aligned
        ),
        earlierThanOneFrame125=sum(
            r["prematureDense"] and r["dense"] + 1 / 30 < r["pixel"] - EPS
            for r in aligned
        ),
        largestDifferenceBeforePixels=max(r["preMax"] for r in aligned),
        earlier125=sum(r["dense"] < r["old"] for r in aligned),
        bothDifferent=len(finite),
        firstSeenOnly125=sum(
            np.isfinite(r["dense"]).item() and not np.isfinite(r["old"])
            for r in aligned
        ),
        earlierByMoreThan125ms=sum(r["old"] - r["dense"] > 0.125 + EPS for r in finite),
        firstExamples=[
            dict(
                seed=r["seed"],
                pair=r["pair"],
                origin=r["origin"],
                frame=r["frame"],
                close=r["dense"],
                difference=r["preMax"],
            )
            for r in aligned
            if r["prematureDense"]
        ][:5],
    )
    if label == "perfusion":
        result["atT90"] = {}
        for offset in [0, 0.25, 0.5]:

            def count(k):
                return sum(r[k] <= r["target"] + offset + EPS for r in aligned)

            result["atT90"][str(offset)] = dict(
                pixel=count("pixel"),
                observed250=count("old"),
                observed125=count("dense"),
                postPixel250=count("postOld"),
                postPixel125=count("postDense"),
            )
    return result


def read188(path=MATRIX):
    rows = get(BANK / "registros.json")
    reports = get(BANK / "intervencion.json")["details"]
    assert len(rows) == 768 and len(reports) == 96
    valid = [r for r in rows if r["idx"] is not None]
    with np.load(path, allow_pickle=False) as f:
        names = f["keys"].tolist()
        lookup = {k: i for i, k in enumerate(names)}
        assert len(lookup) == len(names)
        x = f["x"][[lookup[r["key"]] for r in valid]]
    assert x.shape == (len(valid), 75, 66) and np.isfinite(x).all()
    assert [r["idx"] for r in valid] == list(range(len(valid)))
    old = np.load(BANK / "x.npy", mmap_mode="r")[:, :, 178:]
    np.testing.assert_allclose(old, x[:, ::2], rtol=0, atol=1.0e-6)
    return rows, reports, x, float(np.max(abs(old - x[:, ::2])))


def run(rows, reports, x, axis, threshold):
    out = []
    for h, report in enumerate(reports):
        base = rows[h * 8 : (h + 1) * 8]
        for j, (ia, ib) in enumerate(AXES[axis]):
            a, b = base[ia], base[ib]
            assert a["seed"] == b["seed"] == report["seed"] and a["start"] == b["start"]
            assert (a["slot"], b["slot"]) == (ia, ib)
            frame = report["firstDifference"][axis][j]
            assert frame >= report["protectedFrames"][axis]
            n = round(a["start"] * 30) + 301
            assert frame <= n
            pixel = frame / 30 if frame < n else np.inf
            missing = a["idx"] is None or b["idx"] is None
            aligned = not missing and a["onset"] == b["onset"]
            item = dict(
                seed=a["seed"],
                pair=[ia, ib],
                origin=a["onset"],
                frame=frame,
                aligned=aligned,
                missing=missing,
            )
            if aligned:
                item.update(
                    observation(x[a["idx"]], x[b["idx"]], pixel, a["onset"], threshold)
                )
                if axis == "perfusion":
                    assert a["T"] is not None and b["T"] is None
                    item["target"] = a["start"] + a["T"]
            out.append(item)
    return summarize(out, axis)


def main():
    assert __debug__
    np.testing.assert_array_equal(CLOSE125[::2], CLOSE)
    rows, reports, x, error = read188()
    out = {"absoluteErrorOnSharedWindows": error}
    for key, thresh in [("any", 0), ("above1e-4", 1.0e-4), ("above1e-2", 1.0e-2)]:
        out[key] = {axis: run(rows, reports, x, axis, thresh) for axis in AXES}
    check = out["any"]["perfusion"]
    previous = get(HERE / "Prefijos.json")["all"]
    assert check["aligned"] == previous["aligned"]
    assert (
        check["differentBeforePixels250"]
        == previous["features66"]["differentBeforePixels"]
    )
    assert (
        check["atT90"]["0"]["observed250"]
        == check["aligned"] - previous["features66"]["identicalAtT90"]
    )
    write(HERE / "Adelantos.json", out)
    print("Control temporal", check["aligned"], check["atT90"]["0"])


if __name__ == "__main__":
    main()
