"""Lectura de ventanas intercaladas desde cuadros decodificados del mismo MP4."""

import hashlib, json, os, time, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from atlas80 import cv, segment, points, locations, register, patch, relief, run
from previo80 import engine
from campo168 import extra

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "build"
CACHE = BUILD / "ciclos186" / "ventanas"


def intermedio(path, raw, *, posterior=False):
    """Combina el atlas histórico de 39 pasos y otro intervalo de observación."""
    path = Path(path)
    if raw.shape != (39, 150, 4) or not np.isfinite(raw).all():
        raise ValueError("Atlas de entrada inválido")
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    if not cap.isOpened():
        cap = cv.VideoCapture(str(path))
    t = []
    x = []
    frames = []
    stamps = []
    try:
        while cap.isOpened():
            ok, im = cap.read()
            if not ok:
                break
            ts = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not t:
                offset = ts
            ts -= offset
            if ts >= 40:
                break
            if not np.isfinite(ts) or stamps and ts <= stamps[-1]:
                raise ValueError("Reloj")
            if not t or ts - t[-1] >= 0.030:
                x.append(cv.resize(im, (48, 80), interpolation=cv.INTER_AREA))
                t.append(ts)
            if im.shape[:2] != (256, 144):
                im = cv.resize(im, (144, 256), interpolation=cv.INTER_AREA)
            frames.append(im)
            stamps.append(ts)
    finally:
        cap.release()
    if len(t) < 8:
        raise ValueError("Video demasiado breve")
    x = np.stack(x)
    t = np.array(t)
    seg = segment(t, x)
    if isinstance(seg, str):
        raise ValueError(seg)
    z, q = run(engine().tracker, x[seg["ids"]][None])
    p = points(t, x, seg, z[0], q[0])
    if isinstance(p, str):
        raise ValueError(p)
    coords = locations(p)
    base = coords[0]
    stamps = np.array(stamps)

    def average(left, right):
        l, r = np.searchsorted(stamps, [left, right])
        if l == r:
            raise ValueError("Ventana vacía")
        frame = np.zeros_like(frames[0], dtype="f")
        for im in frames[l:r]:
            cv.accumulate(im, frame)
        frame /= np.float32(r - l)
        return frame

    first = average(0, np.nextafter(seg["before"], np.inf))
    tpl = relief(first)
    var = (
        cv.boxFilter(tpl.astype("f") ** 2, -1, (13, 13))
        - cv.boxFilter(tpl.astype("f"), -1, (13, 13)) ** 2
    )
    detail = np.sqrt(np.maximum(0, patch(var, base)))
    strength = detail / (4 + detail)
    res = abs(
        patch(cv.GaussianBlur(first, (5, 5), 0.95), base)[:, ::-1].astype("e")
        - raw[0, :, :3]
    )
    if res.astype("f").mean() > 0.1:
        raise ValueError(f"Geometría {path.stem} {res.mean()}")
    mid = np.empty_like(raw)
    mid[0] = raw[0]
    mid[-1] = raw[
        -1
    ]  # Relleno de forma para campo168.extra. Se descarta al intercalar.
    for i in range(37):
        left = seg["start"] + 0.5 + i * 0.25 - 2.5e-7
        im = average(left, left + 0.25)
        # El anclaje con la siguiente localización se conserva solo como control del piloto.
        prior = 0.5 * (coords[i + 1] + coords[i + 2]) if posterior else coords[i + 1]
        xy, q, _ = register(tpl, relief(im), base, prior, strength)
        mid[i + 1, :, :3] = patch(cv.GaussianBlur(im, (5, 5), 0.95), xy)[:, ::-1]
        mid[i + 1, :, 3] = q
    y = extra(np.stack([raw, mid]))
    out = np.empty((75, 66), "f")
    out[::2] = y[0]
    out[1::2] = y[1, :37]
    return out, seg["start"]


def one(arg):
    folder, path = arg
    with np.load(folder / "raw" / (path.stem + ".npz")) as f:
        assert f["digest"].item() == hashlib.sha256(path.read_bytes()).hexdigest()
        x = f["x"]
        start = f["start"].item()
    if not x.size:
        return None
    save = CACHE / "retardo" / (path.stem + ".npy")
    save.parent.mkdir(exist_ok=True, parents=True)
    if save.exists():
        y = np.load(save)
        assert y.shape == (75, 66) and np.isfinite(y).all()
        return y
    try:
        out, s = intermedio(path, x)
    except Exception:
        print("fallo", path.stem, flush=True)
        raise
    assert abs(start - s) < 1e-6 and np.isfinite(out).all()
    temp = save.with_suffix(f".{os.getpid()}.tmp.npy")
    np.save(temp, out)
    temp.replace(save)
    return out


def folders(k):
    home = BUILD / "ciclos186" / "banco" if k == 191 else BUILD / f"ciclos{k - 5}"
    return [home / name for name in ("173" if k == 191 else str(k), "deriva", "estres")]


def jobs(k):
    for folder in folders(k):
        if folder.name != "estres":
            continue
        movies = {v.stem: v for v in folder.glob("*/clips/*.mp4")}
        rows = json.loads((folder / "registros.json").read_text())
        for r in rows:
            if r["idx"] is not None:
                yield folder, movies[r["key"]]


def process(k, pool, limit=None):
    todo = list(jobs(k))[:limit]
    start = time.monotonic()
    out = []
    ids = []
    for j, (task, z) in enumerate(
        zip(todo, pool.map(one, todo, chunksize=2), strict=True), 1
    ):
        assert z is not None
        out.append(z)
        ids.append(task[1].stem)
        if j % 100 == 0 or j == len(todo):
            print(k, j, round(time.monotonic() - start, 2), flush=True)
    if not limit:
        temp = CACHE / f"{k}.tmp.npz"
        np.savez(temp, x=np.stack(out), keys=ids)
        temp.replace(CACHE / f"{k}.npz")


if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.getenv("WORKERS", 4))) as pool:
        for k in map(int, sys.argv[1:]):
            process(k, pool, int(os.getenv("LIMIT", 0)) or None)
