"""Comparación exploratoria por toma. El RGB reconstruido no participa en entrenamiento ni decisión."""

import csv
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import numpy as np

from rgb319 import DEST, ROOT, TABLE

DETAIL = ROOT / "SinPerdida323.csv"


def init():
    import cv2
    import torch

    torch.set_num_threads(1)
    cv2.setNumThreads(1)


def lossless(key):
    import cv2 as cv

    path = DEST / (key + ".rgb")
    mp4 = path.with_suffix(".mp4")
    cap = cv.VideoCapture(str(mp4))
    w, h = [
        int(cap.get(q)) for q in (cv.CAP_PROP_FRAME_WIDTH, cv.CAP_PROP_FRAME_HEIGHT)
    ]
    cap.release()
    assert w * h > 0
    out = DEST / (key + ".rgb.mp4")
    if not out.exists():
        tmp = DEST / (key + ".partial.mp4")
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pixel_format",
                "rgb24",
                "-s",
                f"{w}x{h}",
                "-r",
                "30",
                "-i",
                str(path),
                "-an",
                "-c:v",
                "libx264rgb",
                "-threads",
                "1",
                "-preset",
                "ultrafast",
                "-crf",
                "0",
                str(tmp),
            ],
            check=True,
        )
        tmp.replace(out)
    cap = cv.VideoCapture(str(out), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    digest = sha256()
    while True:
        ok, im = cap.read()
        if not ok:
            break
        digest.update(cv.cvtColor(im, cv.COLOR_BGR2RGB))
    cap.release()
    assert digest.hexdigest() == sha256(path.read_bytes()).hexdigest()
    return out


def extract(key):
    from atlas181 import detail
    from datos186 import transform
    from local142 import registered

    raw, _ = registered(lossless(key))
    if raw is None:
        return None
    return transform(detail(raw[None]))[0]


def export():
    from senal315 import predict as old

    from lector322 import analyze
    from sello322 import verify
    from senal321 import predict

    verify()
    init()
    with TABLE.open() as f:
        pairs = list(csv.DictReader(f))
    out = []
    jobs = [r for r in pairs if r["bank"] == "gemelos" and int(r["seed"]) >= 27000073]
    assert len(jobs) == 48
    with ProcessPoolExecutor(5, initializer=init) as pool:
        inputs = list(
            pool.map(extract, [r[k] for r in jobs for k in ["event", "control"]])
        )
    use = [i for i, v in enumerate(inputs) if v is not None]
    x = np.stack([inputs[i] for i in use])
    ix = {j: i for i, j in enumerate(use)}
    print("Perfiles", len(use), flush=True)
    for version, z in [("316", old(x)), ("322", predict(x)[:, 2:])]:
        for j, r in enumerate(jobs):
            a, b = ix.get(2 * j), ix.get(2 * j + 1)
            ok = a is not None and b is not None
            out.append(
                {
                    "seed": r["seed"],
                    "long": j % 2,
                    "T": r["T"],
                    "model": version,
                    "pred": float(np.median(z[a, :, 1])) if ok else None,
                    "p": float(z[a, :, 0].mean()) if ok else None,
                    "control": float(z[b, :, 0].mean()) if ok else None,
                    "identical": int(np.array_equal(x[a], x[b])) if ok else None,
                }
            )
    with DETAIL.open("w", newline="") as f:
        w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    observations = []
    for r in pairs:
        if r["bank"] == "gemelos":
            continue
        for role in ("event", "control"):
            key = r[role]
            z = analyze(lossless(key))
            observations.append(
                {
                    "seed": int(r["seed"]),
                    "role": role,
                    "key": key,
                    "route": z["route"],
                    "readers": {
                        k: (z[k] or {}).get("t90") for k in ("244", "316", "322")
                    },
                }
            )
    (ROOT / "CasosRGB323.json").write_text(json.dumps(observations, indent=2) + "\n")
    verify()


def audit():
    from pares320 import stats

    with DETAIL.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 96
    cases = json.loads((ROOT / "CasosRGB323.json").read_text())
    assert len(cases) == 4
    out = {"cases": cases}
    for ver in ("316", "322"):
        selected = [r for r in rows if r["model"] == ver]
        assert len(selected) == 48
        out[ver] = (
            stats(selected)
            if all(r["pred"] for r in selected)
            else {"missing": [r["seed"] for r in selected if not r["pred"]]}
        )
    print(out)
    (ROOT / "SinPerdida323.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
