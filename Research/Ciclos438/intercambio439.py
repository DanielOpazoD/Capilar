"""Medir pares después del cruce verdadero. La información aquí es solo diagnóstica."""

import argparse
import csv
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import monotonic, sleep

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build"
RAW = BUILD / "ciclos438/tejido439"
REGIONS = ("centro", "anillo", "resto", "vecino", "fondo")
BANKS = {
    "436": ("banco", "Evaluacion436.csv"),
    "436R": ("bancor", "Confirmacion436R.csv"),
}


def decode(path, row, indices):
    import cv2 as cv

    assert sha256(path.read_bytes()).hexdigest() == row["sha"]
    cv.setNumThreads(1)
    decoder = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        assert decoder.isOpened()
        assert decoder.get(cv.CAP_PROP_FPS) == 30
        assert int(decoder.get(cv.CAP_PROP_FRAME_COUNT)) == 301 + round(
            row["start"] * 30
        )
        keep = set(indices)
        frames = []
        for i in range(1 + int(indices[-1])):
            if not decoder.grab():
                raise ValueError("Video truncado")
            if i in keep:
                ok, img = decoder.retrieve()
                assert ok
                frames.append(img[:, :, ::-1])
        assert len(frames) == len(indices)
        return np.stack(frames)
    finally:
        decoder.release()


def compare(arrival, stall, label):
    """Inserta únicamente la huella del otro caso y repite con el exterior.

    Se calcula el contraste rojo/verde logarítmico del pulpejo menos el resto
    del dedo a lo largo de los 15 cuadros. Este es un instrumento de control
    interpretable, no un resultado del lector 436.
    """
    assert arrival.shape == stall.shape == (*label.shape, 3)
    assert arrival.dtype == stall.dtype == np.uint8 and len(label) == 15
    assert 0 <= label.min() and label.max() < len(REGIONS)
    ids = label.ravel()
    diff = np.abs(arrival.astype(np.int16) - stall)
    n = np.bincount(ids, minlength=5)
    delta = diff.sum(-1)
    changed = np.bincount(ids, weights=(delta > 0).ravel(), minlength=5)
    weight = np.bincount(ids, weights=delta.ravel(), minlength=5)
    result = {}
    for j, name in enumerate(REGIONS):
        result[name + "_n"] = int(n[j])
        result[name + "_changed"] = int(changed[j])
        result[name + "_L1"] = int(weight[j])
    foot = label < 2
    ref = label == 2

    def mean(a, b):
        return float(np.sum(a, where=b, dtype=float) / b.sum())

    def color(x):
        return 100 * np.log(
            (x[..., 0].astype(float) + 1) / (x[..., 1].astype(float) + 1)
        )

    def score(a):
        return mean(a, foot) - mean(a, ref)

    a, b = color(arrival), color(stall)
    inside = np.where(foot, a, b)
    exterior = np.where(foot, b, a)
    score0 = score(b)
    result["local"] = score(inside) - score0
    result["external"] = score(exterior) - score0
    result["total"] = score(a) - score0
    assert abs(result["total"] - result["local"] - result["external"]) < 1e-8
    result["frames"] = int(np.any(delta > 0, axis=(1, 2)).sum())
    result["framesFoot"] = int(np.any((delta > 0) & foot, axis=(1, 2)).sum())
    result["meanFoot"] = mean(delta, foot) / 3
    result["meanOutside"] = mean(delta, ~foot) / 3
    result["peak"] = int(diff.max())
    return result


def samples(seed, bank, meta):
    path = RAW / f"{seed}.npz"
    src = BUILD / "ciclos432" / BANKS[bank][0]
    raw = (src / "meta" / f"{seed}.json").read_bytes()
    assert json.loads(raw) == meta
    expected = sha256(raw + (HERE / "regenerar439.py").read_bytes()).hexdigest()
    with np.load(path, allow_pickle=False) as data:
        assert data["proof"].item() == expected
        indices = data["indices"]
        by_scene = defaultdict(dict)
        for r in meta:
            if r["case"] != "nula":
                key = r["family"], r["light"], r["motion"]
                by_scene[key][r["case"], r["crf"]] = r
        assert len(by_scene) == 4
        for (family, light, motion), scene in by_scene.items():
            mask = data[f"mask{motion}"]
            for crf in (0, 18, 28):
                a, b = (scene[k, crf or 18] for k in ("llega", "detenida"))
                assert a["start"] == b["start"]
                assert indices[0] == round(30 * (a["start"] + a["T"]))
                assert len(indices) == 30 and indices[-1] == indices[0] + 44
                if crf:
                    aa, bb = (
                        decode(src / "clips" / (r["key"] + ".mp4"), r, indices)
                        for r in (a, b)
                    )
                else:
                    aa, bb = (data[r["key"]] for r in (a, b))
                for t in (0, 1):
                    s = slice(15 * t, 15 * t + 15)
                    yield {
                        "bank": bank,
                        "seed": seed,
                        "family": family,
                        "light": light,
                        "motion": motion,
                        "goal": a["T"],
                        "limit": b["limit"],
                        "glove": a["glove"],
                        "contrast": a["contrast"],
                        "arrival": a["key"],
                        "control": b["key"],
                        "crf": crf,
                        "offset": t,
                        **compare(aa[s], bb[s], mask[s]),
                    }


def process(task):
    seed, bank, wait = task
    start = monotonic()
    while not (RAW / f"{seed}.npz").exists() and monotonic() - start < wait:
        sleep(2)
    src = BUILD / "ciclos432" / BANKS[bank][0]
    rows = list(
        samples(seed, bank, json.loads((src / f"meta/{seed}.json").read_text()))
    )
    assert len(rows) == 24
    return rows


def generate(workers, wait=0):
    tasks = []
    metadata = {}
    for bank, (folder, filename) in BANKS.items():
        with (HERE.parent / "Ciclos432" / filename).open() as stream:
            rr = list(csv.DictReader(stream))
        assert len(rr) == 960
        tasks.extend(
            (seed, bank, wait) for seed in sorted({int(r["seed"]) for r in rr})
        )
        metadata.update({r["key"]: r for r in rr})
    assert len(tasks) == 96 and len(metadata) == 1920
    selected = []
    with ProcessPoolExecutor(workers) as pool:
        for i, rows in enumerate(pool.map(process, tasks), 1):
            for r in rows:
                arrival, control = metadata[r["arrival"]], metadata[r["control"]]
                assert float(arrival["T"]) == r["goal"] and not control["T"]
                r["fp"] = int(bool(control["final_side"])) if r["crf"] else ""
                r["answer"] = int(bool(arrival["final_side"])) if r["crf"] else ""
                selected.append(r)
            if i % 8 == 0:
                print(i, flush=True)
    with (HERE / "Intercambios439.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(selected[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(selected)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--wait", type=int, default=0)
    args = p.parse_args()
    generate(args.workers, args.wait)
