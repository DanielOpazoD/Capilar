"""Capturar las mismas 192 escenas en dos formatos a partir de cada flujo RGB24 original."""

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
HOME = HERE.parents[1] / "build/ciclos330/codec"
CLIPS = HOME / "reto/clips"
FIRST = 27800001
SEEDS = range(FIRST, FIRST + 96)
FORMATS = ("mp4", "rgb")


def initialize():
    import banco323 as b
    import sinperdida323 as loss

    loss.init()
    b.ROOT = HOME.parent
    b.ARMS["codec"] = FIRST
    assert b.ARMS["frontera"] < FIRST
    b.init("codec")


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
    assert 7.5 <= t < 8.5
    # El segundo bloque alterna ambas variables con respecto al primero.
    # Por banda y brazo, tres manos por cámara y tres por nivel de contraste.
    i = seed - FIRST
    arm = int(4 * (t - 7.5)) ^ ((i % 48) // 12) ^ (3 if i >= 48 else 0)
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
                movie = native if kind == "mp4" else rgb
                cap = cv.VideoCapture(
                    str(movie), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1]
                )
                assert (
                    cap.isOpened()
                    and cap.get(cv.CAP_PROP_FPS) == 30
                    and cap.get(cv.CAP_PROP_FRAME_COUNT) == 301 + round(30 * r["start"])
                )
                cap.release()
                key = sha256(f"330/{kind}/{src}".encode()).hexdigest()[:24]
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
    assert set(SEEDS).isdisjoint(range(27500001, 27500097))
    for history in ("Tomas323.csv", "PilotoRGB.csv", "../Ciclos324/Tomas329.csv"):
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
    assert len(rows) == len({r["key"] for r in rows}) == 384
    assert len({r["sourceKey"] for r in rows}) == 192
    c = Counter(
        (r["arm"], r["format"], int((r["T"] - 7.5) * 4))
        for r in rows
        if r["T"] is not None
    )
    assert len(c) == 32 and set(c.values()) == {6}
    for variable, expected in (("camera", 3), ("amplified", 3), ("moment", 2)):
        cells = Counter(
            (
                r["arm"],
                int((r["T"] - 7.5) * 4),
                r["contrast"] > 1 if variable == "amplified" else r[variable],
            )
            for r in rows[::4]
        )
        assert set(cells.values()) == {expected}
    for j in range(0, 384, 4):
        group = rows[j : j + 4]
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
