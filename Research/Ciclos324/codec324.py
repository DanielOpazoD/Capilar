"""Capturar las mismas 192 escenas en cuatro formatos a partir de cada flujo RGB24 original."""

import argparse
import csv
import json
import subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build/ciclos324/codec"
CLIPS = HOME / "reto/clips"
FIRST = 27300001
SEEDS = range(FIRST, FIRST + 96)
FORMATS = ("mp4", "rgb", "hevc", "yuv444")


def initialize():
    import banco323 as b
    import sinperdida323 as loss

    loss.init()
    b.ROOT = HOME.parent
    b.ARMS["codec"] = FIRST
    b.ARMS["frontera"] = FIRST + 10000
    b.init("codec")


def encode(path, kind, wh, crf):
    out = path.with_suffix("." + kind + ".mp4")
    codec, pixel, config = (
        (
            "libx265",
            "yuv420p",
            [
                "-tag:v",
                "hvc1",
                "-x265-params",
                "log-level=error:pools=none:frame-threads=1:wpp=0:bframes=0:rc-lookahead=0:scenecut=0",
            ],
        )
        if kind == "hevc"
        else (
            "libx264",
            "yuv444p",
            ["-x264-params", "bframes=0:rc-lookahead=0:mbtree=0:scenecut=0"],
        )
    )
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
            wh,
            "-r",
            "30",
            "-i",
            str(path),
            "-an",
            "-c:v",
            codec,
            "-threads",
            "1",
            "-preset",
            "veryfast",
            "-crf",
            str(crf),
            "-pix_fmt",
            pixel,
            "-tune",
            "zerolatency",
            *config,
            str(out),
        ],
        check=True,
    )
    return out


def work(seed):
    import banco69
    import banco323 as b
    import capturar82
    import cv2 as cv
    import sinperdida323 as loss
    from rgb319 import mirror

    result = HOME / "reto" / f"{seed}.json"
    if result.exists():
        rows = json.loads(result.read_text())
        for m in rows:
            capturar82.process((CLIPS / (m["key"] + ".mp4"), m["sha"]))
        return seed
    g = b.g.base
    states = list(g.series(g.NAME, seed))
    h = states[0][1]
    g.sim.material(h, states[0][0])
    h.baseMaps = {}
    t = states[0][0]["goal"]
    arm = (int(2 * (t - 6)) + (seed - FIRST) // 12) % 4
    rows = []
    with TemporaryDirectory(dir=HOME) as tmp:
        folder = Path(tmp)
        loss.DEST = folder
        for j in (2 * arm, 2 * arm + 1):
            r = states[j][0]
            assert r["arm90"] == arm and (r["goal"] is None) == bool(j % 2)
            camera = g.sim.Shade(r, h)
            camera.refine = True
            src = r["key"]
            path = folder / (src + ".rgb")
            shim = SimpleNamespace(
                PIPE=subprocess.PIPE,
                Popen=lambda *a, target=path, **kw: mirror(target, *a, **kw),
            )
            with patch.object(banco69, "subprocess", shim):
                meta = g.paint(h, r, folder, camera, g.sim.fields)
            native = folder / (src + ".mp4")
            assert meta["sha256"] == sha256(native.read_bytes()).hexdigest()
            rgb = loss.lossless(src)
            raw = sha256(path.read_bytes()).hexdigest()
            H, W = h.rest.shape[:2]
            assert path.stat().st_size == 3 * W * H * (301 + round(30 * r["start"]))
            for i, kind in enumerate(FORMATS):
                if kind == "mp4":
                    movie = native
                elif kind == "rgb":
                    movie = rgb
                else:
                    movie = encode(path, kind, f"{W}x{H}", r["crf"])
                cap = cv.VideoCapture(
                    str(movie), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1]
                )
                assert (
                    cap.isOpened()
                    and cap.get(cv.CAP_PROP_FPS) == 30
                    and cap.get(cv.CAP_PROP_FRAME_COUNT) == 301 + round(30 * r["start"])
                )
                cap.release()
                key = sha256(f"324/{kind}/{src}".encode()).hexdigest()[:24]
                file = CLIPS / (key + ".mp4")
                movie.replace(file)
                digest = sha256(file.read_bytes()).hexdigest()
                label = g.ARMS[arm]
                cam = b.design(seed)[0]
                row = {
                    "key": key,
                    "sourceKey": src,
                    "bank": "estres",
                    "seed": seed,
                    "arm": label,
                    "arm90": label,
                    "camera": cam,
                    "camera81": cam,
                    "slot": 2 * i + j % 2,
                    "index82": 2 * i + j % 2,
                    "glove": meta["glove"],
                    "format": kind,
                    "raw": raw,
                    "start": float(r["start"]),
                    "T": r["goal"],
                    "ceiling": r["ceiling"],
                    "crf": r["crf"],
                    "contrast": r["tissue81"],
                    "tissue81": r["tissue81"],
                    "exposure81": r["exposure81"],
                    "moment": r["schedule90"]["cameraStart"],
                    "sha": digest,
                    "fps": 30,
                    "bytes": file.stat().st_size,
                }
                rows.append(row)
        rows.sort(key=lambda r: r["slot"])
        for i, r in enumerate(rows):
            r["paired82"] = rows[i ^ 1]["key"]
            capturar82.process((CLIPS / (r["key"] + ".mp4"), r["sha"]))
    part = result.with_suffix(".part")
    part.write_text(json.dumps(rows, allow_nan=False))
    part.replace(result)
    return seed


def generate(workers):
    for folder in (CLIPS, HOME / "raw"):
        folder.mkdir(parents=True, exist_ok=True)
    for history in ("Tomas323.csv", "PilotoRGB.csv"):
        with (HERE.parent / "Ciclos318" / history).open() as f:
            assert not set(SEEDS).intersection(
                int(r["seed"]) for r in csv.DictReader(f)
            )
    with ProcessPoolExecutor(workers, initializer=initialize) as pool:
        pending = [pool.submit(work, seed) for seed in SEEDS]
        for i, task in enumerate(as_completed(pending), 1):
            s = task.result()
            if i % 4 == 0 or i == 1:
                print(i, s, flush=True)
    rows = [
        r for s in SEEDS for r in json.loads((HOME / "reto" / f"{s}.json").read_text())
    ]
    for r in rows:
        # El adaptador de perfiles añade un campo de texto a la copia para el lector antiguo.
        r.pop("mode", None)
    assert len(rows) == len({r["key"] for r in rows}) == 768
    assert len({r["sourceKey"] for r in rows}) == 192
    c = Counter(
        (r["arm"], r["format"], int((r["T"] - 6) * 2))
        for r in rows
        if r["T"] is not None
    )
    assert len(c) == 64 and set(c.values()) == {6}
    for j in range(0, 768, 8):
        group = rows[j : j + 8]
        for k in (0, 1):
            assert len({r["raw"] for r in group[k::2]}) == 1
            assert [r["format"] for r in group[k::2]] == list(FORMATS)
            assert all((r["T"] is None) == bool(k) for r in group[k::2])
    tmp = HOME / "reto.tmp"
    tmp.write_text(json.dumps(rows, allow_nan=False) + "\n")
    tmp.replace(HOME / "reto.json")
    print("Preparadas", len(rows), "películas")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5, choices=range(1, 7))
    generate(parser.parse_args().workers)
