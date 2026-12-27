"""Truncar el MP4 sin recodificar. Solo comparar registros, sin llamar al lector de T90."""

import json
import subprocess
import sys
import time
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import reposo69 as legacy
from prefijos219 import c, capture, decode, extract

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2] / "build"
ROOT = BUILD / "ciclos234/banco"
OUT = ROOT / "cortes"
DELAYS = (0.0, 0.25, 0.5, 1.0)
GRID = legacy.GRID.copy()


def source(path):
    data = decode(path)
    t, _x, stamps, full = data
    assert len(t) == len(stamps) and len(full) == len(t)
    np.testing.assert_allclose(stamps, np.arange(len(stamps)) / 30, rtol=0, atol=1e-8)
    return data


def cut(path, reference, until):
    n = int(np.searchsorted(reference[2], until + 1e-8, side="right"))
    assert 8 <= n < len(reference[2])
    with TemporaryDirectory(dir=OUT) as tmp:
        dest = Path(tmp) / "fin.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-threads",
                "1",
                "-i",
                str(path),
                "-map",
                "0:v:0",
                "-frames:v",
                str(n),
                "-an",
                "-map_metadata",
                "-1",
                "-c:v",
                "copy",
                str(dest),
            ],
            check=True,
        )
        data = source(dest)
        for x, y in zip(data, reference, strict=True):
            assert np.array_equal(x, y[:n]), (x.shape, y.shape, n)
    return data


def retrospective(data):
    """Adaptar el calendario de 80 exclusivamente a observaciones cerradas. Sin cola artificial."""
    t, x, stamps, full = data
    with patch.object(legacy, "END", 0.0), patch.object(legacy, "GRID", GRID[:14]):
        initial = legacy.segment(t, x)
    if isinstance(initial, str):
        return {"reason": initial, "n": 0}
    n = int(np.sum(initial["start"] + c.CLOSE <= t[-1] + 1e-8))
    if not n:
        return {"reason": "sin ventana", "n": 0}
    with (
        patch.object(legacy, "END", float(c.CLOSE[n - 1])),
        patch.object(legacy, "GRID", GRID[: 14 + n]),
    ):
        seg = legacy.segment(t, x)
        if isinstance(seg, str):
            return {"reason": seg, "n": 0}
        assert initial["start"] == seg["start"]
        z, q = c.atlas80.run(c.tracker(), x[seg["ids"]][None])
        p = legacy.points(t, x, seg, z[0], q[0])
        if isinstance(p, str):
            return {"reason": p, "n": 0}
        raw = extract(stamps, full, (seg, p, n))
    return {"reason": "ok", "n": n, "start": seg["start"], "raw": raw}


def diff(a, b):
    out = {
        "n": a["n"],
        "full": b["n"],
        "reason": a["reason"],
        "fullReason": b["reason"],
    }
    m = min(a["n"], b["n"])
    if not m:
        return out
    out["shift"] = abs(a["start"] - b["start"])
    if out["shift"] > 1e-8:
        return out
    x = a["raw"][: m + 1].astype(float)
    y = b["raw"][: m + 1].astype(float)
    d = np.abs(x - y)
    out.update(
        equal=np.array_equal(x, y),
        rest=float(d[0, :, :3].max()),
        skin=float(d[1:, :127, :3].max()),
        changed=int(np.any(d > 0, axis=(1, 2)).sum()),
    )
    return out


def compare_pair(a, b):
    row = diff(a, b)
    m = min(a["n"], b["n"])
    if row.get("shift", 1.0) > 1e-8:
        return row

    def trace(record):
        x = record["raw"][1 : m + 1, :127, :3].astype(float)
        return np.median(x[..., 1] - x[..., 0], axis=1)

    z = trace(a) - trace(b)
    # Dos ventanas contiguas con el mismo signo.
    strength = float(
        np.where(z[1:] * z[:-1] > 0, np.minimum(abs(z[1:]), abs(z[:-1])), 0.0).max(
            initial=0
        )
    )
    row.update(sustained=strength)
    return row


def sample(root, seed, arm, pilot=False):
    rows = json.loads((root / f"{seed}.json").read_text())
    pair = rows[2 * arm : 2 * arm + 2]
    a, b = pair
    assert a["T"] is not None and b["T"] is None and a["start"] == b["start"]
    assert pilot or (a["paired82"] == b["key"] and b["paired82"] == a["key"])
    end = a["start"] + a["T"]
    records = []
    out = {"seed": seed, "arm": arm, "observations": [], "archive": []}
    for r in pair:
        path = root / "clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        original = source(path)
        all80 = retrospective(original)
        all219 = capture(original)
        cached = root.parent / "raw" / (r["key"] + ".npz")
        if not pilot:
            with np.load(cached) as f:
                assert f["digest"].item() == r["sha"]
                old = (
                    {"n": 38, "reason": "ok", "start": f["start"].item(), "raw": f["x"]}
                    if f["x"].size
                    else {"n": 0, "reason": "sin registro"}
                )
                assert old["n"] in (0, 38) and all80["n"] in (0, 38)
                # El archivo usa MPS en el Mac. Ambas ramas del experimento se recalculan con CPU fija.
                out["archive"].append(diff(all80, old))
        partial = []
        for delay in DELAYS:
            short = cut(path, original, end + delay)
            seg = legacy.segment(*short[:2])
            partial.append(
                (
                    retrospective(short),
                    capture(short),
                    seg if isinstance(seg, str) else "ok",
                    len(short[0]),
                )
            )
        records.append((all80, all219, partial))
    for i, d in enumerate(DELAYS):
        items = [p[i] for _, _, p in records]
        obs = {
            "delay": d,
            "frames": [z[3] for z in items],
            "original80": [z[2] for z in items],
        }
        assert len(set(obs["frames"])) == 1
        for k, label in enumerate(["acortado80", "progresivo219"]):
            x, y = [p[k] for p in items]
            full = [r[k] for r in records]
            obs[label] = {
                "revision": [diff(v, w) for v, w in zip([x, y], full, strict=True)],
                "actual": compare_pair(x, y),
            }
        out["observations"].append(obs)
    return out


def one(task):
    seed, arm = task
    root = ROOT / "estres/reto"
    until = time.monotonic() + 2400
    while True:
        assert time.monotonic() < until
        if (ROOT / "estres/audit" / f"{seed}.json").exists():
            break
        time.sleep(5)
    z = sample(root, seed, arm)
    (OUT / f"{seed}.json").write_text(json.dumps(z, indent=1, allow_nan=False) + "\n")
    return z


if __name__ == "__main__":
    assert __debug__
    OUT.mkdir(parents=True, exist_ok=True)
    if "--piloto" in sys.argv:
        z = sample(BUILD / "ciclos144/149/prueba", 6700001, 0, pilot=True)
        assert z == sample(BUILD / "ciclos144/149/prueba", 6700001, 0, pilot=True)
        print("Piloto de repetibilidad superado")
    else:
        tasks = [(14300001 + 4 * i, i % 4) for i in range(24)]
        for task in tasks:
            row = one(task)
            print(row["seed"], flush=True)
