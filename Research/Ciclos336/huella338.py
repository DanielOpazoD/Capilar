"""Comparación de imágenes gemelas. Las coordenadas conocidas solo se usan en esta auditoría."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import cv2 as cv
import numpy as np

from camara337 import geometry
from simulador338 import CLIPS, SEEDS, B, design, setup


def decode(r, xy):
    path = CLIPS / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30
    n = round(r["start"] * 30)
    h = sha256()
    ids = []
    a = []
    clips = []
    try:
        for i in range(n + 301):
            ok, im = cap.read()
            assert ok
            ids.append(sha256(im).digest())
            if r["camera"] == "rgb":
                h.update(cv.cvtColor(im, cv.COLOR_BGR2RGB))
            if i < n:
                continue
            j = i - n
            # Malla de zonas proyectada por los movimientos globales conocidos.
            q = xy[j]
            bounds = np.array(im.shape[1::-1]) - 1
            if 15 <= j <= 51 and (q[0] >= 5).all() and (q[0] <= bounds - 5).all():
                rg = cv.getRectSubPix(im, (11, 11), tuple(q[0]))
                clips.append(np.mean(rg[:, :, 2] >= 252))
            x = cv.remap(im, q[:, None, :], None, cv.INTER_LINEAR)[:, 0].astype("f")
            x[np.any((q < 0) | (q > bounds), axis=1)] = np.nan
            a.append(x[:, 2] - x[:, 1])
        assert not cap.read()[0]
    finally:
        cap.release()
    if r["camera"] == "rgb":
        assert h.hexdigest() == r["feed"]
    return ids, np.array(a), float(np.mean(clips)) if clips else None


def persistent(d, threshold):
    # En 8 cuadros seguidos (267 ms), al menos tres zonas con cambio del mismo signo.
    # Elegir el primer final de ventana. La comparación usa los dos desenlaces.
    v = np.lib.stride_tricks.sliding_window_view(d, 8, axis=0)
    ok = (np.all(v >= threshold, axis=2).sum(1) >= 3) | (
        np.all(v <= -threshold, axis=2).sum(1) >= 3
    )
    idx = np.flatnonzero(ok)
    return float((idx[0] + 7) / 30) if len(idx) else None


def audit(seed):
    from banco323 import g

    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    assert cfg["wave"] and not cfg["move"]
    p, _ = b.sim.material(h, cfg)
    n = round(cfg["start"] * 30)
    H, W = h.rest.shape[:2]
    q = np.broadcast_to(p, (301, 13, 2)).copy()
    if design(seed)[2] & 2:
        mat = b.paths(cfg["schedule90"], W, H)[1]
        q = q @ mat[:, :, :2].transpose(0, 2, 1) + mat[:, None, :, 2]
    moved = q + geometry(W, n, n + 301, seed)[0][n:, None, :].astype("f")
    rows = json.loads((B / f"meta/{seed}.json").read_text())
    pairs = {}
    for r in rows:
        if r["family"] == "nula":
            continue
        pairs.setdefault((r["family"], r["camera"], r["contrast"]), []).append(r)
        if r["camera"] == "rgb":
            twin = next(
                t
                for t in rows
                if t["camera"] == "perfil"
                and t["T"] == r["T"]
                and t["family"] == "hill"
                and t["contrast"] == 1
            )
            assert twin["feed"] == r["feed"]
    out = []
    for (family, camera, contrast), (a, c) in pairs.items():
        assert a["T"] and not c["T"] and a["start"] == c["start"]
        xy = q if camera == "anterior" else moved
        x, v, red = decode(a, xy)
        y, w, _ = decode(c, xy)
        diff = next(
            (i for i, (l, r) in enumerate(zip(x, y, strict=True)) if l != r), None
        )
        assert diff is None or diff > n
        out.append(
            {
                "key": a["key"],
                "control": c["key"],
                "seed": seed,
                "family": family,
                "camera": camera,
                "contrast": contrast,
                "T": a["T"],
                "limit": c["limit"],
                "first": (diff - n) / 30 if diff is not None else None,
                "half": persistent(v - w, 0.5),
                "one": persistent(v - w, 1),
                "two": persistent(v - w, 2),
                "outOfView": int(np.isnan(v).sum()),
                "red": red,
                "redBefore": a["clipRed"],
                "opticalT": a["opticalT"],
                "opticalStop": c["opticalT"],
                "amplitude": a["opticalAmplitude"],
            }
        )
    return out


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Habilitar aserciones")
    with ProcessPoolExecutor(3, initializer=setup) as pool:
        rows = []
        for i, batch in enumerate(pool.map(audit, SEEDS), 1):
            rows.extend(batch)
            if i % 5 == 0:
                print(i, flush=True)
    assert len(rows) == 400
    with (B / "Gemelos338.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
