"""Experimento pareado. Nunca se importa desde el lector de una película."""

import csv
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch

import cv2 as cv
import numpy as np
from luz355 import adjusted, representation, settings
from red355 import estimate
from serie342 import init

from banco366 import HERE, OLD, B
from perfiles366 import get, ready


def pairs(rr):
    groups = defaultdict(dict)
    for i, r in enumerate(rr):
        if r["case"] == "nula" or (r["case"] == "llega" and r["slot"] != r["match"]):
            continue
        key = tuple(r.get(k) for k in ("seed", "family", "motion", "light", "crf"))
        assert r["case"] not in groups[key]
        groups[key][r["case"]] = i
    return [(v["llega"], v["detenida"]) for v in groups.values()]


def image(record):
    import atlas80 as a

    key = record["key"]
    ready(B / f"optica/meta/{record['seed']}.json")
    path = OLD / f"clips/{key}.mp4"
    assert sha256(path.read_bytes()).hexdigest() == record["sha"]
    t, x = a.decode(path)
    s = a.segment(t, x)
    z, q = a.run(a.tracker(), x[s["ids"]][None])
    p = a.points(t, x, s, z[0], q[0])
    calls = []
    register = a.register

    def record_xy(*args):
        result = register(*args)
        calls.append(result[0])
        return result

    windows = a.windows(path, s)
    with (
        patch.object(a, "register", record_xy),
        patch.object(a, "windows", lambda *args: windows),
    ):
        samples = a.extract(path, s, p)
    with np.load(OLD / f"fotos/{key}.npz", allow_pickle=False) as saved:
        assert np.array_equal(samples, saved["raw"]), key
    exact = (
        windows[-3:]
        if abs(s["start"] - record["start"]) < 1e-6
        else a.windows(path, dict(s, start=record["start"]))[-3:]
    )
    before = np.load(B / f"optica/clips/{key}.npy", allow_pickle=False)
    # RGB antes de codificar y BGR del decodificador se expresan ambos como BGR.
    stages = np.stack((before, exact, windows[-3:]))
    return (
        stages,
        np.array(calls[-3:])[:, :127],
        samples[:, :127, :3].astype("f"),
        s["start"],
    )


AXIS = np.array([-1.0, 0.74, 0.26])


def optical(images, xy):
    from atlas80 import patch as sample

    colors = np.array(
        [
            [
                sample(cv.GaussianBlur(im, (5, 5), 0.95), p)[:, ::-1]
                for im, p in zip(frames, xy, strict=True)
            ]
            for frames in images
        ]
    )
    return (np.log(colors + 0.5) @ AXIS * 100).mean(axis=(1, 2))


def run(pair):
    x, y = pair
    out = B / f"puentes/{x['key']}.json"
    if out.exists():
        return json.loads(out.read_text())
    a, u, r, sa = image(x)
    b, v, s, sb = image(y)
    locked = ((optical(b, u) - optical(a, u)) + (optical(b, v) - optical(a, v))) / 2
    free = (optical(b, v) - optical(a, u))[-1]

    def relative(sample):
        return ((100 * np.log((sample[-3:] + 0.5) / (sample[:1] + 0.5))) @ AXIS).mean()

    d = {
        "rgb": locked[0],
        "mp4": locked[1],
        "time": locked[2],
        "tracking": free,
        "rest": relative(s) - relative(r),
        "movement": float(np.linalg.norm(v - u, axis=2).mean()),
        "startDelta": abs(sa - sb),
    }
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, allow_nan=False))
    tmp.replace(out)
    return d


def evaluate():
    (B / "puentes").mkdir(exist_ok=True)
    result = []
    import torch

    torch.set_num_threads(1)
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for tag in ("oldFactor", "oldEstres"):
            rr, z = get(tag)
            ix = pairs(rr)
            futures = pool.map(run, [(rr[i], rr[j]) for i, j in ix])
            x = representation(z, settings())
            m = estimate(x)
            before = z["g"] * 0.74 + z["b"] * 0.26
            after = adjusted(z, settings()) @ np.array([0.74, 0.26])
            signals = {
                "zone": np.mean(before, axis=2),
                "light": np.mean(after, axis=2),
                "median": np.median(after, axis=2),
                "scaled": x[:, :, 13],
                "network": m["deficit"],
            }
            for n, ((i, j), d) in enumerate(zip(ix, futures, strict=True)):
                r, s = rr[i], rr[j]
                truth = np.mean(s["latent"][-3:]) - np.mean(r["latent"][-3:])
                val = {
                    k: float(y[j, -3:].mean() - y[i, -3:].mean())
                    for k, y in signals.items()
                }
                # Denominador único por par para comparar unidades ópticas antes de normalizar.
                amp = float(max(1.5, np.median(x[[i, j], 0, 34] * 25)))
                result.append(
                    dict(
                        bank=tag[3:],
                        seed=r["seed"],
                        key=r["key"],
                        stop=s["key"],
                        crf=r["crf"],
                        lightType=r["light"],
                        family=r["family"],
                        motion=r["motion"],
                        T=r["T"],
                        truth=truth,
                        amp=amp,
                        **d,
                        **val,
                    )
                )
                if n % 20 == 0:
                    print(tag, n, flush=True)
    assert len(result) == 342
    with (HERE / "Etapas367.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(result)


if __name__ == "__main__":
    evaluate()
