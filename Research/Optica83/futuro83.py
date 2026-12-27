"""Diagnóstico pos-sello. Perturbar solo el futuro del seguimiento de baja resolución."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build/r83"
CUT = 4.875
END = 0.625 + 0.25 * np.arange(38)
K = int(np.count_nonzero(END <= CUT))
ARMS = {"prueba": 3720000, "testigo": 3721000}
MODES = ("repetir", "congelar", "invertir", "perfil")
EPS = 1e-6


def inputs():
    for arm, initial in ARMS.items():
        for offset in (1, 2, 3, 25, 26, 27):
            seed = initial + offset
            rows = json.loads((HOME / arm / f"{seed}.json").read_text())
            for slot in (2, 3):
                r = rows[slot]
                assert (r["index82"], r["seed"]) == (slot, seed)
                yield arm, seed, slot, r["key"], r["sha"]


def change(t, x, start, mode):
    future = t > start + CUT
    assert future.any() and (~future).any()
    a = x.copy()
    if mode == "congelar":
        a[future] = x[np.flatnonzero(~future)[-1]]
    elif mode == "invertir":
        a[future] = 255 - x[future]
    else:
        assert mode == "repetir"
    assert np.array_equal(a[~future], x[~future])
    return a


def read(path, t, x):
    import atlas80
    from banco81 import compact
    from previo80 import engine

    row = engine().muestra(path, t, x)
    seg = row.get("seg")
    points = row.get("points")
    if not isinstance(seg, dict) or not isinstance(points, dict):
        return None
    profile = compact(atlas80.extract(path, seg, points))
    return float(seg["start"]), profile, atlas80.locations(points)


def process(task):
    from previo80 import engine
    from reposo69 import decode

    arm, seed, slot, key, digest = task
    path = HOME / arm / "clips" / f"{key}.mp4"
    assert sha256(path.read_bytes()).hexdigest() == digest
    engine()
    t, x = decode(path)
    original = read(path, t, x.copy())
    meta = dict(arm=arm, seed=seed, slot=slot, original=original is not None)
    if original is None:
        return meta, {}
    start, data, xy = original
    views = {"original": original}
    meta.update(start=start, futureFrames=int(np.count_nonzero(t > start + CUT)))
    for mode in MODES[:3]:
        mutated = change(t, x, start, mode)
        meta[mode + "Frames"] = int(np.any(mutated != x, axis=(1, 2, 3)).sum())
        views[mode] = read(path, t, mutated)
    negative = data.copy()
    negative[K + 1 :, :, :3] = 255 - data[K + 1 :, :, :3]
    assert np.array_equal(data[: K + 1], negative[: K + 1])
    views["perfil"] = start, negative, xy
    assert sha256(path.read_bytes()).hexdigest() == digest
    return meta, views


def compare(a, b, out_a, out_b):
    if b is None:
        return {"lost": True}
    start, x, xy = a
    moved, y, uv = b
    shift = moved - start
    # Ventanas cuyo cierre nominal no sobrepasa el corte en ninguna ejecución.
    n = int(np.count_nonzero(END + max(0.0, shift) <= CUT + 1e-9))
    delta = np.abs(y[: n + 1].astype("f") - x[: n + 1].astype("f"))
    raw = np.abs(out_a[:, :n] - out_b[:, :n])
    date = np.abs(out_b[:, :n, 5].mean(0) - out_a[:, :n, 5].mean(0))
    return dict(
        lost=False,
        shift=shift,
        n=n,
        maxXY=float(np.linalg.norm(uv[: n + 1] - xy[: n + 1], axis=-1).max()),
        maxRGB=float(delta[..., :3].max()),
        meanRGB=float(delta[..., :3].mean()),
        maxQuality=float(delta[..., 3].max()),
        changedProfile=bool(delta.any()),
        maxOutput=float(raw.max(initial=0.0)),
        changedOutput=bool((raw > EPS).any()),
        maxDate=float(date.max(initial=0.0)),
        perWindowRGB=delta[1:, :, :3].max((1, 2)).tolist(),
        perWindowOutput=raw.max((0, 2)).tolist(),
        perWindowDate=date.tolist(),
    )


def summarize(items):
    valid = [r for r in items if not r["lost"]]
    by_date = []
    for i, end in enumerate(END[:K]):
        group = [r for r in valid if r["n"] > i]
        by_date.append(
            dict(
                close=float(end),
                n=len(group),
                changed=sum(r["perWindowOutput"][i] > EPS for r in group),
                maxOutput=max((r["perWindowOutput"][i] for r in group), default=None),
                maxDate=max((r["perWindowDate"][i] for r in group), default=None),
            )
        )
    return dict(
        attempted=len(items),
        lost=len(items) - len(valid),
        comparable=len(valid),
        changedStart=sum(abs(r["shift"]) > 1e-9 for r in valid),
        changedProfile=sum(r["changedProfile"] for r in valid),
        changedOutput=sum(r["changedOutput"] for r in valid),
        lostOrChangedOutput=len(items)
        - len(valid)
        + sum(r["changedOutput"] for r in valid),
        sameStartChangedOutput=sum(
            r["changedOutput"] and abs(r["shift"]) <= 1e-9 for r in valid
        ),
        peaks={
            k: max((r[k] for r in valid), default=None)
            for k in ("maxXY", "maxRGB", "maxQuality", "maxOutput", "maxDate")
        },
        byDate=by_date,
    )


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    from sellar83 import verify

    verify()
    import torch

    from inferir83 import load, predict

    assert K == 18
    todo = list(inputs())
    assert len(todo) == 24
    torch.set_num_threads(2)
    nets = load()
    rows = []
    with ProcessPoolExecutor(4) as pool:
        for meta, views in pool.map(process, todo):
            rows.append(meta)
            if not views:
                continue
            names = [k for k, v in views.items() if v is not None]
            batch = np.stack([views[k][1] for k in names])
            outputs = dict(zip(names, predict(nets, batch), strict=True))
            for mode in MODES:
                meta[mode] = compare(
                    views["original"],
                    views[mode],
                    outputs["original"],
                    outputs.get(mode),
                )
    verify()
    summary = {
        mode: summarize([r[mode] for r in rows if r["original"]]) for mode in MODES
    }
    full = dict(
        cut=CUT,
        windows=K,
        tolerance=EPS,
        clips=len(rows),
        missingOriginal=sum(not r["original"] for r in rows),
        seal=sha256((HERE / "Sello.json").read_bytes()).hexdigest(),
        script=sha256(Path(__file__).read_bytes()).hexdigest(),
        summary=summary,
        rows=rows,
    )
    path = HERE / "Futuro.json"
    part = path.with_suffix(".tmp")
    part.write_text(json.dumps(full, indent=1, allow_nan=False) + "\n")
    part.replace(path)
    for mode, s in summary.items():
        print(mode, {k: v for k, v in s.items() if k != "byDate"})


if __name__ == "__main__":
    main()
