"""Generar contrafactuales de la frontera de 8 s, sin abrir modelos ni perfiles.

Desde Research/Ciclos330 ejecutar en Bash con el entorno de investigación instalado.

set -eo pipefail
source ./entorno.sh
basepath=$PYTHONPATH
cd ../Ciclos168/simulador
source ./entorno.sh
cd ../reto
source ./entorno.sh
export PYTHONPATH="$basepath:$PWD:$cap330/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap330"
"$P" -Bu reto330.py --workers 4
"$P" -Bu reto330.py --verificar

Se guardan 48 grupos de cuatro en build/ciclos330/reto. Cada fila de
manifiesto.json corresponde a clips/<key>.mp4. El orden dentro del grupo
es 7,7 s, 8,3 s, detención de la segunda curva y detención de la primera.
El campo virtual conserva el T90 de la trayectoria completa emparejada.
El campo T queda nulo al detenerse y ceiling es la fracción residual de
la amplitud. Se alternan los dos límites para desacoplarlos de la velocidad.
"""

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos330/reto"
CLIPS = ROOT / "clips"
SEEDS = range(27900001, 27900049)
TIMES = (7.7, 8.3, 8.3, 7.7)


def setup():
    from banco323 import g, schedule

    g.SEEDS, g.ROOT, g.FOLDER = SEEDS, ROOT, CLIPS
    g.setup()
    g.base.schedule = schedule
    g.base.sim.pool_init()
    cv.setNumThreads(1)


def key(seed, j):
    return sha256(f"reto330/{seed}/{j}".encode()).hexdigest()[:24]


def residual(seed, j):
    if j < 2:
        return 0.0
    flip = ((seed - SEEDS.start) // 4) % 2
    return (0.11, 0.105)[(j % 2) ^ flip]


def check(seed, rows):
    assert len(rows) == 4
    assert len({r["start"] for r in rows}) == 1
    n = round(rows[0]["start"] * 30)
    assert n > 0
    caps = []
    for j, r in enumerate(rows):
        assert r["seed"] == seed and r["key"] == key(seed, j)
        assert r["paired82"] == key(seed, 3 - j) and r["slot"] == j
        assert r["virtual"] == TIMES[j] and r["ceiling"] == residual(seed, j)
        assert r["T"] == (TIMES[j] if j < 2 else None)
        assert all(
            r[k] == rows[0][k]
            for k in ("arm", "camera", "contrast", "moment", "crf", "glove")
        )
        file = CLIPS / (r["key"] + ".mp4")
        assert sha256(file.read_bytes()).hexdigest() == r["sha"]
        cap = cv.VideoCapture(str(file), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 30
        assert cap.get(cv.CAP_PROP_FRAME_COUNT) == n + 301
        assert int(cap.get(cv.CAP_PROP_FOURCC)).to_bytes(4, "little").lower() in {
            b"avc1",
            b"h264",
        }
        caps.append(cap)
    try:
        for i in range(n + 301):
            clips = [cap.read()[1] for cap in caps]
            assert all(im is not None for im in clips)
            if i <= n:
                assert all(np.array_equal(im, clips[0]) for im in clips[1:])
            for j in (2, 3):
                if i - n < rows[j]["forkFrame"]:
                    assert np.array_equal(clips[j], clips[3 - j])
        assert not any(cap.read()[0] for cap in caps)
    finally:
        for cap in caps:
            cap.release()


def generate(seed):
    from banco323 import g

    target = ROOT / f"{seed}.json"
    if target.is_file():
        check(seed, json.loads(target.read_text()))
        return seed
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    arm = (seed - SEEDS.start) % 4
    cfg.update(arm90=arm, exposure81=1.0)
    camera = g.design(seed)[0]
    start = round(cfg["start"] * 30)
    ts = np.arange(-start, 301) / 30
    previous = []
    rows = []
    for j, t in enumerate(TIMES):
        lim = residual(seed, j)
        r = dict(cfg, virtual=t, key=key(seed, j), goal=t)
        if lim:
            r.update(goal=None, case="parada", mode="brusca", ceiling=lim, soft=0.0)
        cam = b.sim.Shade(r, h)
        cam.refine = True
        meta = b.paint(h, r, CLIPS, cam, b.sim.fields)
        assert cam.n == 300
        d = b.sim.fields(h, r, ts)[3]
        fork = None
        if lim:
            reference = previous[3 - j]
            i = int(np.flatnonzero(reference < lim)[0])
            assert np.allclose(d, np.maximum(reference, lim), rtol=0, atol=1e-7)
            assert abs(float(d.min()) - lim) < 1e-7 and d.min() > 0.10
            fork = i - start
            assert 0 < fork <= round(30 * t)
        else:
            assert abs(float(d[start + round(30 * t)]) - 0.10) < 1e-7
            assert np.all(d[ts < t - 1e-7] > 0.10)
            previous.append(d)
        rows.append(
            {
                "seed": seed,
                "key": r["key"],
                "slot": j,
                "T": r["goal"],
                "virtual": t,
                "ceiling": lim,
                "stop": 1 - lim if lim else None,
                "paired82": key(seed, 3 - j),
                "forkFrame": fork,
                "arm": b.ARMS[arm],
                "camera": camera,
                "contrast": r["tissue81"],
                "moment": r["schedule90"]["cameraStart"],
                "crf": r["crf"],
                "glove": meta["glove"],
                "format": "mp4",
                "fps": 30,
                "start": float(r["start"]),
                "sha": meta["sha256"],
            }
        )
    check(seed, rows)
    b.atomic(target, rows)
    return seed


def verify(seed):
    check(seed, json.loads((ROOT / f"{seed}.json").read_text()))
    return seed


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 6))
    parser.add_argument("--verificar", action="store_true")
    args = parser.parse_args()
    if not args.verificar:
        CLIPS.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(
        args.workers, initializer=None if args.verificar else setup
    ) as pool:
        jobs = [pool.submit(verify if args.verificar else generate, s) for s in SEEDS]
        for i, f in enumerate(as_completed(jobs), 1):
            seed = f.result()
            if i == 1 or i % 4 == 0:
                print(i, seed, flush=True)
    rows = [r for s in SEEDS for r in json.loads((ROOT / f"{s}.json").read_text())]
    assert len(rows) == len({r["key"] for r in rows}) == 192
    assert len(list(CLIPS.glob("*.mp4"))) == 192
    cells = Counter((r["arm"], r["virtual"], r["ceiling"]) for r in rows)
    assert len(cells) == 24 and sorted(cells.values()) == [6] * 16 + [12] * 8
    assert set(
        Counter((r["arm"], r["camera"], r["contrast"] > 1) for r in rows[::4]).values()
    ) == {3}
    dest = ROOT / "manifiesto.json"
    if args.verificar or dest.exists():
        assert rows == json.loads(dest.read_text())
    else:
        tmp = dest.with_suffix(".part")
        tmp.write_text(json.dumps(rows, indent=1, allow_nan=False) + "\n")
        tmp.replace(dest)
    print("Verificados", len(SEEDS), "grupos y", len(rows), "videos", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    main()
