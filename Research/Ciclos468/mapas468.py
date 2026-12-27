"""Reconstrucción ciega para 466 y 472. El lector recibe píxeles y centros."""

import sys
import json
import time
import os
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import cv2 as cv
import numpy as np
import centro462

WORK = Path(__file__).resolve().parents[2] / "build/ciclos468"
LOCAL = WORK / "local468"
OLD = WORK.parent / "ciclos462" / "local462"


def bank(number):
    if number == "466":
        from extension466 import banco466

        return banco466
    if number == "472":
        import banco472

        return banco472
    raise ValueError(number)


def keys(number, tag):
    b = bank(number)
    deadline = time.monotonic() + 900
    for seed in b.GROUPS[tag]:
        while not (b.ROOT / "meta" / f"{seed}.json").is_file():
            if time.monotonic() > deadline:
                raise TimeoutError(seed)
            time.sleep(2)
    ids = [
        row["key"]
        for seed in b.GROUPS[tag]
        for row in json.loads((b.ROOT / "meta" / f"{seed}.json").read_text())
    ]
    assert len(ids) == len(set(ids)) == 9 * len(b.GROUPS[tag])
    return [(b.ROOT, k) for k in ids]


def worker():
    cv.setNumThreads(1)


def cache(job):
    root, key = job
    path = root / "clips" / (key + ".mp4")
    info = root / "fotos" / (key + ".json")
    deadline = time.monotonic() + 1200
    while not info.is_file():
        if time.monotonic() > deadline:
            raise TimeoutError(info)
        time.sleep(2)
    meta = json.loads(info.read_text())
    proof = sha256(path.read_bytes()).hexdigest()
    assert meta["sha"] == proof
    if "reject" in meta:
        summary, samples = centro462.extract(path, meta)
    else:
        with np.load(info.with_suffix(".npz"), allow_pickle=False) as z:
            assert z["sha"].item() == proof
            summary, samples = centro462.extract(path, z)
    dst = LOCAL / (key + ".npz")
    tmp = dst.with_suffix(".tmp.npz")
    np.savez(
        tmp, summary=json.dumps(summary, allow_nan=False), sha=proof, **(samples or {})
    )
    tmp.replace(dst)
    return key


def estimate(job):
    from superficie468 import combine

    root, key = job
    directory = OLD if root.parent.name == "ciclos462" else LOCAL
    with np.load(directory / (key + ".npz"), allow_pickle=False) as z:
        assert (
            z["sha"].item()
            == sha256((root / "clips" / (key + ".mp4")).read_bytes()).hexdigest()
        )
        summary = json.loads(z["summary"].item())
        samples = {k: z[k] for k in z.files if k not in ("summary", "sha")}
        return key, combine(summary, samples or None)


def run(mode, number, tags):
    LOCAL.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    with ProcessPoolExecutor(
        int(os.getenv("CAP_468", "5")), initializer=worker
    ) as pool:
        for tag in tags:
            jobs = keys(number, tag)
            if mode == "cache":
                if number != "472":
                    raise ValueError("Usar el archivo histórico 462 para 466")
                for i, _ in enumerate(pool.map(cache, jobs), 1):
                    if not i % 36:
                        print(
                            number,
                            tag,
                            i,
                            round(time.perf_counter() - start, 1),
                            flush=True,
                        )
            elif mode == "map":
                out = dict(pool.map(estimate, jobs))
                assert len(out) == len(jobs)
                dst = WORK / f"superficie{number}{tag}.json"
                tmp = dst.with_suffix(".partial")
                tmp.write_text(json.dumps(out, allow_nan=False))
                tmp.replace(dst)
            else:
                raise ValueError(mode)
            print(number, tag, "ok", round(time.perf_counter() - start, 1), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones activas")
    run(sys.argv[1], sys.argv[2], sys.argv[3:])
