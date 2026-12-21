"""Registro de prefijos disponibles, sin esperar a una trayectoria de 9,875 s."""

import sys
from pathlib import Path
import numpy as np
import cv2 as cv

sys.path.append(str(Path(__file__).resolve().parents[1] / "Ciclos198/registro"))
import causal198 as c
from atlas80 import locations, relief, register, patch
from rutas216 import T, read


def tracking(t, x):
    s = c.retirada(t, x)
    if s is None:
        return None, "sin retirada"
    start = s["start"]
    closes = start + c.CLOSE
    n = int((closes <= t[-1] + 1e-8).sum())
    gaps = np.flatnonzero(np.diff(t) > 0.085)
    if gaps.size:
        n = min(n, int((closes <= t[gaps[0]]).sum()))
    if not n:
        return None, "sin cierre completo"
    # El intervalo termina 125 ms después de la última muestra del rastreador.
    q = start + c.GRID[: 14 + n]
    q[:4] = np.linspace(0, s["before"], 4)
    q[4:6] = s["enter"] + np.array([0.02, 0.24])
    q[6:12] = np.linspace(min(s["enter"] + 0.54, start - 0.35), start - 0.25, 6)
    ids = c.at(t, q)
    if (np.diff(ids) <= 0).any() or (t[ids[14:]] >= closes[:n] - 1e-8).any():
        return None, "calendario"
    y = x[ids]
    block = np.pad(y, ((0, 38 - n), (0, 0), (0, 0), (0, 0)), mode="edge")
    z = c.atlas80.run(c.tracker(), block[None])[0][0, :, : 14 + n]
    vis = z[:, :, :, 2].mean(axis=(0, 2))
    if (vis[:4] > 0.55).sum() < 3 or (vis[6:12] < 0.55).sum() < 2:
        return None, "reposo o compresión"
    p = c.coordenadas(y, z)
    for j in range(n):
        if not c.valida({"xy": p["xy"][: 15 + j]}, vis[: 15 + j]):
            n = j
            break
    if not n:
        return None, "geometría inicial"
    p["xy"] = p["xy"][: 14 + n]
    return (s, p, n), "ok"


def extract(t, images, state):
    s, p, n = state
    if len(t) != len(images):
        raise ValueError("reloj")
    coords = locations(p)
    # Se acumula únicamente lo ya observado. Las ventanas abiertas nunca cuentan.
    rel = t - s["start"]
    ids = np.where(
        (rel >= 0.46) & (rel < c.CLOSE[n - 1] - 1e-7),
        np.floor(4 * (rel - 0.375) + 1e-6).astype(int) + 1,
        -1,
    )
    ids[t <= s["before"]] = 0
    if (ids == 0).sum() < 6:
        raise ValueError("reposo")
    out = np.empty((n + 1, 150, 4), "f")
    for j in range(n + 1):
        use = np.flatnonzero(ids == j)
        if not len(use):
            raise ValueError("ventana")
        im = np.mean(images[use], axis=0, dtype="f")
        if j == 0:
            base = coords[0]
            tpl = relief(im)
            var = (
                cv.boxFilter(tpl.astype("f") ** 2, -1, (13, 13))
                - cv.boxFilter(tpl.astype("f"), -1, (13, 13)) ** 2
            )
            detail = np.sqrt(np.maximum(0, patch(var, base)))
            strength = detail / (4 + detail)
            xy, quality = base, strength
        else:
            xy, quality, _ = register(tpl, relief(im), base, coords[j], strength)
        out[j, :, :3] = patch(cv.GaussianBlur(im, (5, 5), 0.95), xy)[:, ::-1]
        out[j, :, 3] = quality
    assert np.isfinite(out).all()
    return out.astype("e")


def decode(path, limit=40):
    cap = cv.VideoCapture(str(path))
    sample, frames, stamps, alltimes = [], [], [], []
    try:
        while cap.isOpened():
            ok, img = cap.read()
            if not ok:
                break
            v = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not alltimes:
                base = v
            t = v - base
            if not np.isfinite(t) or (alltimes and t <= alltimes[-1]):
                raise ValueError("reloj")
            if t >= min(40, limit):
                break
            if abs(img.shape[1] / img.shape[0] - 9 / 16) > 0.04:
                raise ValueError("formato vertical")
            if not stamps or t - stamps[-1] >= 0.030:
                stamps.append(t)
                sample.append(cv.resize(img, (48, 80), interpolation=cv.INTER_AREA))
            alltimes.append(t)
            frames.append(cv.resize(img, (144, 256), interpolation=cv.INTER_AREA))
    finally:
        cap.release()
    if len(stamps) < 8:
        raise ValueError("demasiado breve")
    return tuple(map(np.asarray, (stamps, sample, alltimes, frames)))


def capture(data):
    t, x, a, f = data
    result, reason = tracking(t, x)
    if result is None:
        return dict(reason=reason, n=0)
    return dict(
        reason=reason, n=result[2], start=result[0]["start"], raw=extract(a, f, result)
    )


def truncate(data, until):
    t, x, a, f = data
    return t[t <= until], x[t <= until], a[a <= until], f[a <= until]


def job(row):
    from hashlib import sha256

    path, key, sha, check = row
    file = T / "registro" / (key + ".npz")
    if file.exists():
        with np.load(file) as a:
            assert a["sha"].item() == sha
        return
    assert sha256(path.read_bytes()).hexdigest() == sha
    data = decode(path)
    d = capture(data)
    checks = []
    if check and d["n"]:
        for pos in (5, 15, 25, 35):
            if pos >= d["n"]:
                continue
            alt = capture(truncate(data, d["start"] + c.CLOSE[pos] + 0.06))
            assert alt["n"] == pos + 1 and d["start"] == alt["start"]
            np.testing.assert_array_equal(alt["raw"], d["raw"][: pos + 2])
            checks.append(pos)
    np.savez(file, sha=sha, checks=np.asarray(checks, int), **d)


def folders():
    for label, start, count, step in [
        ("banco/173/prueba", 11700001, 48, 3),
        ("banco/173/testigo", 11700101, 48, 3),
        ("banco/deriva/reto", 11800001, 48, 3),
        ("banco/estres/reto", 11900001, 96, 3),
        ("frontera/reto", 12000001, 32, 1),
    ]:
        for j in range(0, count, step):
            yield T / label / f"{start + j}.json"


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    import time

    (T / "registro").mkdir(exist_ok=True)
    files = list(folders())
    count = 0
    with ProcessPoolExecutor(2) as pool:
        while files:
            tasks = []
            for file in files.copy():
                if not file.exists():
                    continue
                rows = read(file)
                tasks.extend(
                    (
                        file.parent / "clips" / (r["key"] + ".mp4"),
                        r["key"],
                        r["sha"],
                        i == 0 and int(file.stem) % 4 == 1,
                    )
                    for i, r in enumerate(rows)
                )
                files.remove(file)
            if not tasks:
                time.sleep(4)
            for _ in pool.map(job, tasks):
                count += 1
                if count % 32 == 0:
                    print(count, flush=True)
    assert count == 768
