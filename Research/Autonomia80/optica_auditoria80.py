"""Integridad de 96 MP4, comparación óptica pareada. No se ejecuta ningún lector."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import cv2 as cv
import numpy as np
from camara79 import transform
from optica80 import ARMS, DEST, ROOT, SEEDS, frames, sha, save
from realismo78 import geometry, metrics

HERE = Path(__file__).resolve().parent
REF = HERE.parent / "Observacion78" / "Realismo.json"
METRICS = [
    "d18_red",
    "d18_green",
    "d18_blue",
    "d18_near_ceiling_r",
    "d18_texture_pct",
    "d18_crease_contrast_pct",
    "d18_delta_green",
    "d18_delta_rg",
    "motion_max_d",
    "tracking_disagreement_d",
]
CONDITIONS = ("original", "codec", "rodilla79", "calida79", "normal", "estres")


def paired(paths, meta):
    start = meta[0]["start"]
    assert start == meta[1]["start"]
    expected = round(start * 30) + 301
    for path in paths:
        cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        assert cap.isOpened() and cap.get(cv.CAP_PROP_FRAME_COUNT) == expected
        assert abs(cap.get(cv.CAP_PROP_FPS) - 30) < 1.0e-5
        cap.release()
    first = None
    collect = []
    select = set(range(round(start * 30) + 15, round(start * 30) + 46, 3))
    n = 0
    for (i, a), (j, b) in zip(*(frames(f) for f in paths), strict=True):
        assert i == j and a.shape == b.shape
        if first is None and not np.array_equal(a, b):
            first = i
        if i in select:
            collect.append(a)
        n += 1
    assert n == expected and len(collect) == 11
    return expected if first is None else first, collect


def sample(path, start):
    frameset = set(range(round(start * 30) + 15, round(start * 30) + 46, 3))
    data = []
    for i, im in frames(path):
        if i in frameset:
            data.append(im)
        if len(data) == 11:
            break
    assert len(data) == 11
    return data


def check(name, seed):
    file = DEST / (str(seed) + ".json")
    if not file.exists():
        raise ValueError(f"Faltan películas de {seed}")
    src = ROOT / name
    targets = json.loads((src / f"{seed}.json").read_text())[:2]
    doc = json.loads(file.read_text())
    rows = doc["rows"]
    assert len(rows) == 6
    g = geometry(name, targets[0])
    data = {}
    diff = {}
    for cond in ("original", *ARMS):
        if cond == "original":
            files = [src / "clips" / (m["key"] + ".mp4") for m in targets]
            assert all(sha(f) == m["sha"] for f, m in zip(files, targets, strict=True))
            orig = files[0]
        else:
            group = [r for r in rows if r["arm"] == cond]
            files = []
            for r, m in zip(group, targets, strict=True):
                assert r["paired"] == m["key"] and r["name"] == name
                assert all(
                    r[k] == m[k] for k in ("T", "start", "seed", "mode", "glove")
                )
                path = DEST / "clips" / (r["key"] + ".mp4")
                assert r["sha"] == sha(path)
                files.append(path)
        diff[cond], images = paired(files, targets)
        assert diff[cond] >= diff["original"], (name, seed, diff)
        if g:
            data[cond] = metrics(images, g)
    if g:
        # Misma mano y mismo positivo con transformación original de 79, borrada al terminar.
        with TemporaryDirectory(dir=DEST) as work:
            movies = {
                k: Path(work) / (k + ".mp4") for k in ("codec", "calida", "rodilla")
            }
            transform(orig, movies, {})
            assert sha(movies["codec"]) == next(
                r["sha"] for r in rows if r["arm"] == "codec"
            )
            for arm in ("rodilla", "calida"):
                data[arm + "79"] = metrics(sample(movies[arm], targets[0]["start"]), g)
    return dict(
        seed=seed,
        glove=targets[0]["glove"],
        T=targets[0]["T"],
        fork=targets[1]["fork"],
        firstDifference=diff,
        metrics=data,
    )


def summary(reports):
    d = json.loads(REF.read_text())["metrics"]
    use = [r for r in reports if r["metrics"]]
    out = dict(
        hands=len(reports),
        usable=len(use),
        matchedPrefixHands=sum(
            all(
                v >= r["firstDifference"]["original"]
                for v in r["firstDifference"].values()
            )
            for r in reports
        ),
        preForkDifferences=sum(
            r["firstDifference"]["original"] < r["fork"] for r in reports
        ),
        gloveHands=sum(r["glove"] for r in reports),
    )
    values = {}
    for metric in METRICS:
        ref = d.get(metric, {}).get("example")
        field = dict(example=ref)
        for k in CONDITIONS:
            v = np.array([r["metrics"][k][metric] for r in use])
            field[k] = dict(
                median=float(np.median(v)),
                q10=float(np.quantile(v, 0.1)),
                q90=float(np.quantile(v, 0.9)),
            )
            if ref is not None:
                field[k]["medianAbsDistance"] = float(np.median(abs(v - ref)))
                if k in ("normal", "estres"):
                    prev = "rodilla79" if k == "normal" else "calida79"
                    b = np.array([r["metrics"][prev][metric] for r in use])
                    field[k]["closerThan79"] = int(
                        (np.abs(v - ref) < np.abs(b - ref)).sum()
                    )
        values[metric] = field
    out["metrics"] = values
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--camera", choices=("examen", "replica"))
    p.add_argument(
        "--merge",
        action="store_true",
        help="Solo agregar auditorías de ambas cámaras ya comprobadas.",
    )
    args = p.parse_args()
    for name, seed in SEEDS:
        if args.merge or (args.camera and args.camera != name):
            continue
        file = DEST / (str(seed) + "-audit.json")
        row = check(name, seed)
        save(file, row)
        print(seed, row["firstDifference"], bool(row["metrics"]), flush=True)
    if args.camera:
        raise SystemExit
    videos = json.loads((ROOT / "optica.json").read_text())
    assert len(videos) == len(set(r["key"] for r in videos)) == 96
    assert Counter(r["arm"] for r in videos) == {a: 32 for a in ARMS}
    assert all(sha(DEST / "clips" / (r["key"] + ".mp4")) == r["sha"] for r in videos)
    reports = [
        json.loads((DEST / f"{seed}-audit.json").read_text()) for _, seed in SEEDS
    ]
    out = summary(reports)
    out.update(
        opencv=cv.__version__, manifest=sha(ROOT / "optica.json"), reference=sha(REF)
    )
    save(HERE / "optica80.json", out)
