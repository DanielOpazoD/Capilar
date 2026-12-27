"""Diagnóstico de resolución temporal y muestreo, sin predicciones ni ajuste."""

import numpy as np
from prefijos import get, write, first_observation, BANK, CLOSE, HERE

EPS = 1e-8


def read_pair(a, b):
    arrays = []
    for row in (a, b):
        with np.load(BANK / "raw" / (row["key"] + ".npz")) as f:
            arrays.append(f["x"].astype(np.float64))
    assert all(x.shape == (39, 150, 4) for x in arrays)
    return arrays


def first(delta, origin, threshold=0.0):
    found = np.flatnonzero(delta > threshold)
    return float(CLOSE[found[0]] + origin) if len(found) else np.inf


def pairs():
    rows = get(BANK / "registros.json")
    details = get(BANK / "intervencion.json")["details"]
    profile = np.load(BANK / "x.npy", mmap_mode="r")[:, :, 178:]
    assert len(rows) == 768 and len(details) == 96
    for j in range(0, len(rows), 2):
        a, b = rows[j : j + 2]
        if None in (a["idx"], b["idx"]) or a["onset"] != b["onset"]:
            continue
        assert a["seed"] == b["seed"] == details[j // 8]["seed"]
        assert a["T"] is not None and b["T"] is None
        origin = a["onset"]
        x, y = read_pair(a, b)
        raw = np.max(abs(x[1:, :, :3] - y[1:, :, :3]), axis=-1)
        rgb13 = raw[:, :13].max(1)
        rgb127 = raw[:, :127].max(1)
        delta = first_observation(profile[a["idx"]], profile[b["idx"]], origin)
        frame = details[j // 8]["firstDifference"]["perfusion"][(j // 2) % 4]
        pixel = frame / 30 if frame < round(a["start"] * 30) + 301 else np.inf
        close = CLOSE + origin
        available = close[close > pixel + EPS]
        t = a["start"] + a["T"]
        yield dict(
            target=t,
            pixel=pixel,
            nextClose=float(available[0]) if len(available) else np.inf,
            **{
                f"grid_{n}": next(
                    (
                        t
                        for t in np.linspace(close[0], close[-1], 37 * n + 1)
                        if t > pixel + EPS
                    ),
                    np.inf,
                )
                for n in (2, 4, 8)
            },
            rgb13=first(rgb13, origin),
            rgb127=first(rgb127, origin),
            rgb127_tenth=first(rgb127, origin, 0.1),
            rgb127_one=first(rgb127, origin, 1.0),
            references=first(raw[:, 127:].max(1), origin),
            quality=first(abs(x[1:, :127, 3] - y[1:, :127, 3]).max(1), origin),
            features66=delta,
            seed=a["seed"],
        )


def study(rows, extra):
    t = np.array([r["target"] + extra for r in rows])

    def visible(key):
        return np.array([r[key] for r in rows]) <= t + EPS

    pixel = visible("pixel")
    raw = visible("rgb127")
    sparse = visible("rgb13")
    features = visible("features66")
    close = visible("nextClose")
    assert np.all(~sparse | raw)
    assert np.all(~close | pixel)
    current = close
    for n in (2, 4, 8):
        finer = visible(f"grid_{n}")
        assert np.all(~current | finer) and np.all(~finer | pixel)
        current = finer
    by_key = {k: int(visible(k).sum()) for k in rows[0] if k not in ("target", "seed")}
    # Partición disjunta de todas las parejas. Una diferencia numérica aún no identifica el fenómeno.
    partition = dict(
        samePixels=int((~pixel).sum()),
        changedWaitingForClose=int((pixel & ~close).sum()),
        closedSameTissue=int((close & ~raw).sum()),
        closedOnlyDense=int((close & raw & ~sparse).sum()),
        closedSparse=int((close & sparse).sum()),
    )
    assert sum(partition.values()) == len(rows)
    return dict(
        differentBySource=by_key,
        partition=partition,
        denseBefore66=int((raw & ~features).sum()),
        featuresBeforeDense=int((~raw & features).sum()),
        denseWithoutCompletedPixelChange=int((raw & ~close).sum()),
        featuresWithoutCompletedPixelChange=int((features & ~close).sum()),
    )


def main():
    rows = list(pairs())
    assert len(rows) > 0
    by_delay = {str(k): study(rows, k) for k in (0, 0.25, 0.5)}
    d = by_delay["0"]["differentBySource"]
    reference = get(HERE / "Prefijos.json")["all"]
    assert len(rows) == reference["aligned"]
    assert d["features66"] == len(rows) - reference["features66"]["identicalAtT90"]
    assert d["rgb13"] == len(rows) - reference["sensor"]["identicalAtT90"]
    write(
        HERE / "Densidad.json",
        dict(
            pairs=len(rows),
            hands=len(set(r["seed"] for r in rows)),
            atSecondsAfterT90=by_delay,
        ),
    )
    print("Pares alineados", len(rows))


if __name__ == "__main__":
    main()
