"""Ejecutar el localizador de contacto sobre bancos históricos o nuevos."""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import cv2 as cv
import numpy as np
from trayectoria480 import predict

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos480"
OLD = WORK.parent / "ciclos474"


def rows(num, tag):
    if num == 478:
        file = {"extra": "Extra", "confirmacion": "Confirmacion"}.get(
            tag, "Evaluacion"
        ) + "478.jsonl"
        return [
            r
            for r in map(
                json.loads, (HERE.parent / "Ciclos474" / file).read_text().splitlines()
            )
            if r["tag"] == tag
        ]
    maps = WORK / f"superficie484{tag}.json"
    deadline = time.monotonic() + 1800
    while not maps.is_file():
        if time.monotonic() > deadline:
            raise TimeoutError(tag)
        time.sleep(2)
    surface = json.loads(maps.read_text())
    data = []
    for key, record in surface.items():
        info = WORK / "banco/fotos" / (key + ".json")
        meta = json.loads(info.read_text())
        origin = None
        if "reject" not in meta:
            with np.load(info.with_suffix(".npz"), allow_pickle=False) as z:
                assert z["sha"].item() == meta["sha"]
                origin = float(np.float32(z["start"]))
        data.append(
            dict(key=key, center=record["center"], sha=meta["sha"], origin=origin)
        )
    return data


def one(job):
    path, proof, origin, center = job
    assert sha256(path.read_bytes()).hexdigest() == proof
    return path.stem, predict(path, origin, center)


def run(num, tags):
    assert num in (478, 484)
    folder = (OLD if num == 478 else WORK) / "banco/clips"
    with ProcessPoolExecutor(2, initializer=cv.setNumThreads, initargs=(1,)) as pool:
        for tag in tags:
            data = rows(num, tag)
            start = time.monotonic()
            jobs = [
                (folder / (r["key"] + ".mp4"), r["sha"], r["origin"], r["center"])
                for r in data
            ]
            out = dict(pool.map(one, jobs))
            assert len(out) == len(data) > 0
            dest = WORK / f"trayectoria{num}{tag}.json"
            tmp = dest.with_suffix(".partial")
            tmp.write_text(json.dumps(out, allow_nan=False))
            tmp.replace(dest)
            print(num, tag, len(out), round(time.monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    run(int(sys.argv[1]), sys.argv[2:])
