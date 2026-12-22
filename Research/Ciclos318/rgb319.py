"""Conservar el RGB24 exacto entregado a FFmpeg y contrastarlo con los dos pases H.264."""

import csv
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build/ciclos318"
DEST = BUILD / "rgb319"
TABLE = ROOT / "RGB319.csv"


@contextmanager
def mirror(target, cmd, **kw):
    assert cmd[0] == "ffmpeg" and "rgb24" in cmd
    with subprocess.Popen(cmd, **kw) as proc, target.open("wb") as out:
        send = proc.stdin.write

        def write(data):
            n = send(data)
            assert n == len(data) == out.write(data)
            return n

        with patch.object(proc.stdin, "write", write):
            yield proc


def render(cfg, h, digest):
    import banco69
    from banco317 import g

    path = DEST / (cfg["key"] + ".rgb")
    mp4 = path.with_suffix(".mp4")
    expected = (round(cfg["start"] * 30) + 301) * 3 * np.prod(h.rest.shape[:2])
    if not (
        path.exists()
        and path.stat().st_size == expected
        and mp4.exists()
        and sha256(mp4.read_bytes()).hexdigest() == digest
    ):
        temp = path.with_suffix(".tmp")
        camera = g.base.sim.Shade(cfg, h)
        camera.refine = True
        shim = SimpleNamespace(
            PIPE=subprocess.PIPE, Popen=lambda *a, **kw: mirror(temp, *a, **kw)
        )
        with patch.object(banco69, "subprocess", shim):
            meta = g.base.paint(h, cfg, DEST, camera, g.base.sim.fields)
        assert (
            meta["sha256"] == digest
            and camera.n == 300
            and temp.stat().st_size == expected
        ), (cfg["key"], digest, meta["sha256"])
        temp.replace(path)
    return path


def decoded(files):
    import cv2 as cv

    a, b = [
        cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
        for p in files
    ]
    try:
        assert a.isOpened() and b.isOpened()
        while True:
            ok, x = a.read()
            other, y = b.read()
            assert ok == other
            if not ok:
                break
            yield int(cv.norm(x, y, cv.NORM_INF))
    finally:
        a.release()
        b.release()


def compare(seed, bank, paths, states, i, j, secs):
    s = states[i]
    onset = round(s["start"] * 30)
    n = onset + 301
    q = [paths[k] for k in [i, j]]
    a, b = [np.memmap(p, dtype="u1", mode="r").reshape(n, -1) for p in q]
    diffs = [int(abs(x.astype("i2") - y).max()) for x, y in zip(a, b, strict=True)]
    out = {
        "bank": bank,
        "seed": seed,
        "event": q[0].stem,
        "control": q[1].stem,
        "T": secs,
        "crf": s["crf"],
        "frames": n,
        "rawEvent": sha256(a).hexdigest(),
        "rawControl": sha256(b).hexdigest(),
    }
    variants = {"raw": diffs, "mp4": list(decoded([p.with_suffix(".mp4") for p in q]))}
    if bank == "gemelos":
        variants["again"] = list(
            decoded([BUILD / "compresion" / (p.stem + ".mp4") for p in q])
        )
    for group, d in variants.items():
        assert len(d) == n and not any(d[: onset + 1])
        out[group + "First"] = next((k - onset for k, v in enumerate(d) if v), None)
        out[group + "Count"] = sum(v > 0 for v in d)
        out[group + "Max"] = max(d)
    return out


def quartet(seed):
    from banco317 import g

    import gemelos318 as gm

    a, b, limit = gm.settings(seed)
    cfg, h, _, _ = next(g.base.series(g.base.NAME, seed))
    h.baseMaps = {}
    cfg.update(arm90=(seed - gm.SEEDS.start) % 4, exposure81=1.0)
    with np.load(gm.BUILD / f"{seed}.npz") as f:
        digests = f["sha"].tolist()
    paths = []
    states = []
    for j, t in enumerate([a, b, b, a]):
        s = dict(cfg, virtual=t, goal=t, key=gm.key_for(seed, j))
        if j >= 2:
            s.update(goal=None, case="parada", mode="brusca", ceiling=limit, soft=0.0)
        paths.append(render(s, h, digests[j]))
        states.append(s)
    return [
        compare(seed, "gemelos", paths, states, i, 3 - i, t)
        for i, t in enumerate([a, b])
    ]


def example(bank, seed, j):
    import banco323 as b

    b.init(bank)
    meta = json.loads((BUILD / bank / "reto" / f"{seed}.json").read_text())
    seq = list(b.g.base.series(b.g.base.NAME, seed))
    h = seq[0][1]
    b.g.base.sim.material(h, seq[0][0])
    h.baseMaps = {}
    states = [seq[k][0] for k in (j, j + 1)]
    assert [s["key"] for s in states] == [r["key"] for r in meta[j : j + 2]]
    paths = [
        render(s, h, r["sha"]) for s, r in zip(states, meta[j : j + 2], strict=True)
    ]
    return compare(seed, bank, paths, states, 0, 1, meta[j]["T"])


def export():
    import gemelos318 as gm

    DEST.mkdir(exist_ok=True)
    special = [example("examen", 26700002, 0), example("confirmacion", 26800059, 4)]
    print(special, flush=True)
    with ProcessPoolExecutor(7, initializer=gm.init) as pool:
        data = []
        for i, pair in enumerate(pool.map(quartet, gm.SEEDS), 1):
            data.extend(pair)
            if i % 12 == 0:
                print(i, flush=True)
    with TABLE.open("w", newline="") as f:
        writer = csv.DictWriter(f, data[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data + special)


def audit():
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    data = [r for r in rows if r["bank"] == "gemelos"]
    assert len(data) == 192 and len(rows) == 194
    assert len({r[k] for r in data for k in ("event", "control")}) == 384
    out = {"pairs": len(data), "examples": [r for r in rows if r["bank"] != "gemelos"]}
    for group in ("raw", "mp4", "again"):
        ix = [r for r in data if r[group + "First"]]
        out[group] = {
            "identical": len(data) - len(ix),
            "afterFirstPossible": sum(
                int(r[group + "First"]) > int(np.ceil(float(r["T"]) * 30)) for r in ix
            ),
            "medianChanged": float(np.median([int(r[group + "Count"]) for r in data])),
            "medianFirstMinusRaw": float(
                np.median([int(r[group + "First"]) - int(r["rawFirst"]) for r in ix])
            ),
        }
    print(out)
    (ROOT / "RGB319.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
