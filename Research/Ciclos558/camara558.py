"""Flujos de cámara independientes. Cada archivo se procesa por separado."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import campos552 as prev
import cv2 as cv
import numpy as np
from matrices552 import times

from paneles558 import BANK, BASE, BLOCKS, NEW, WORK, seeds

T = np.arange(2, 41) / 5  # .4–8.0 inclusive
GRID = np.arange(12, 241, 6)
J = np.searchsorted(prev.SAMPLES, GRID)
assert np.array_equal(prev.SAMPLES[J], GRID)


def source(s):
    for k in BANK:
        if s in seeds(k):
            return WORK / k
    if 31087001 <= s <= 31089032:
        return BASE / "ciclos540"
    if 31100001 <= s <= 31100064:
        return prev.WORK / "respaldo"
    return prev.folder(s)


def bank(s):
    return source(s) / ("banco526" if 31071001 <= s < 31074001 else "banco")


def seq(a, n):
    return list(range(a, a + n))


GROUPS = {
    "entrena": seq(31065001, 16)
    + seq(31066001, 16)
    + seq(31067001, 16)
    + seq(31071001, 8)
    + seq(31072001, 8)
    + seq(31097001, 32)
    + seq(31098001, 24)
    + seq(31095001, 48)
    + seq(31087001, 32)
    + seq(31088001, 32),
    "verifica": seq(31064001, 8) + list(seeds("desarrollo"))[:8] + seq(31089001, 32),
    "ajuste": seq(31073001, 8)
    + list(seeds("desarrollo"))[8:]
    + seq(31096001, 48)
    + seq(31100001, 64),
    **{k: list(seeds(k)) for k in NEW},
}
assert len(set(sum(GROUPS.values(), []))) == sum(map(len, GROUPS.values()))


def store(s):
    return (WORK if s >= 31101001 else prev.WORK) / "camara" / f"{s}.npz"


def tiles(video, m, *, support=False):
    """Retícula exterior 12×21 de recuadros de 9 px. Rechazo de piel y de bloques móviles."""
    _, small, t = video
    o = m["onset"]
    ticks = np.rint((t - o) * 30).astype(int)
    sel = np.searchsorted(ticks, GRID)
    hit = (sel < len(t)) & (ticks[sel.clip(max=len(t) - 1)] == GRID)
    f = small[sel.clip(max=len(t) - 1), 1:190]
    # 9×9 por parche, promedio de los 25 centrales con margen frente a movimiento.
    blocks = f.reshape(len(f), 21, 9, 12, 9, 3)[:, :, 2:7, :, 2:7].transpose(
        0, 1, 3, 2, 4, 5
    )
    mid = blocks.mean((3, 4), dtype="f").reshape(len(f), -1, 3)
    ry, rx = np.indices((21, 12)).reshape(2, -1)
    y = ry * 9 + 5
    x = rx * 9 + 4
    cx, cy = np.asarray(m["center"]) * [108, 192]
    outside = np.hypot(x - cx, y - cy) > max(2.65 * m["rad"] * 108, 37)
    ref = mid[1]
    # La selección se hace a 0,60 s y se congela. Ningún valor de la falange entra aquí.
    b, g, r = ref.T
    neutral = (r < 1.10 * g) & (r < 1.13 * b)
    ok = outside & neutral & (ref.min(1) > 14) & (ref.max(1) < 231) & hit[1]
    log = np.log(mid.clip(6, 250))
    delta = log - log[1]
    valid = (mid.min(2) > 10) & (mid.max(2) < 245) & (abs(delta).max(2) < 0.30)
    valid &= (mid[:, :, 2] < 1.18 * mid[:, :, 1]) & hit[:, None]
    out = []
    # Mitades espaciales sin intersección. La segunda verifica la primera.
    for half in (rx < 6, rx >= 6):
        take = ok & half
        mask = valid & take[None]
        n = mask.sum(1)
        d = delta[:, take]
        if len(d[0]) == 0:
            out.append(np.zeros((len(T), 6), "f"))
            continue
        q = mask[:, take]
        d0 = (d * q[:, :, None]).sum(1) / n[:, None].clip(1)
        for _ in range(3):
            w = q / np.maximum(1, np.max(abs(d - d0[:, None]), 2) / 0.028)
            d0 = (d * w[:, :, None]).sum(1) / w.sum(1)[:, None].clip(0.1)
        err = (abs(d - d0[:, None]).mean(2) * q).sum(1) / n.clip(1)
        out.append(np.column_stack((d0, n, err, n / take.sum())))
    ans = np.column_stack(out).astype("f")
    ans[~hit] = 0
    if support:
        return ans, (valid & ok[None]), x, y
    return ans


def extract(video):
    x, m, r, d, p = prev.track(video)
    pick = np.r_[np.arange(66), prev.SAMPLES[28:] - 7]
    return x[pick], r[pick], d, p[prev.SAMPLES - 7], m, tiles(video, m)


def run(s):
    dest = WORK / "fondo" / f"{s}.npy"
    if dest.exists() and store(s).exists():
        return s
    path = bank(s)
    for _ in range(300):
        if (path / f"meta/{s}.json").is_file():
            break
        time.sleep(5)
    rows = json.loads((path / f"meta/{s}.json").read_text())
    assert len(rows) == 9
    reuse = store(s).exists()
    if reuse:
        with np.load(store(s)) as f:
            meta = json.loads(str(f["meta"]))
    elif s < 31101001:
        raise FileNotFoundError(store(s))
    blocks = []
    photos = []
    pre = round(times(s)[0] * 30)
    for i, row in enumerate(rows):
        clip = path / "clips" / (row["key"] + ".mp4")
        assert sha256(clip.read_bytes()).hexdigest() == row["sha"]
        v = prev.frames(clip, round(row["start"] * 30) - pre, pre + 301)
        if reuse:
            photos.append(tiles(v, meta[i]))
        else:
            *parts, raw = extract(v)
            photos.append(raw)
            blocks.append(parts)
    if not reuse:
        x, r, d, xy, meta = zip(*blocks)
        np.savez(
            store(s),
            x=np.asarray(x, "f"),
            raw=np.asarray(r, "f"),
            desc=np.asarray(d, "f"),
            xy=np.asarray(xy, "f"),
            meta=json.dumps(meta),
        )
    assert np.isfinite(photos).all()
    with dest.with_suffix(".tmp").open("wb") as f:
        np.save(f, np.stack(photos))
    dest.with_suffix(".tmp").replace(dest)
    return s


def start():
    cv.setNumThreads(1)


if __name__ == "__main__":
    for folder in ("camara", "fondo"):
        (WORK / folder).mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(int(os.environ.get("CPU", 5)), initializer=start) as pool:
        for group in sys.argv[1:]:
            for j, s in enumerate(pool.map(run, {**GROUPS, **BLOCKS}[group])):
                print(group, j + 1, s, flush=True)
