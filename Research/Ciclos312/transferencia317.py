"""Piloto en desarrollo 149. Comparar tres registros sin cambiar las decisiones del 316."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from huella317 import apply, descriptor

ROOT = Path(__file__).resolve().parent
BANK = ROOT.parents[1] / "build/ciclos144/estres"
DATA = ROOT / "Transferencia317.csv"
MODES = ("previous", "base", "print")


def estimate(frames, hold):
    params = json.loads((ROOT / "Huella317.json").read_text())
    info = descriptor(frames[0], hold)
    if info is None:
        return None
    _, radius, side, f = info
    d = {f"f{i}": v for i, v in enumerate(f)}
    x = np.asarray([d[k] for k in params["features"]])
    return apply(params["model"], x) * [side, 1] * radius


def run(r):
    from dataclasses import replace

    from atlas181 import detail
    from datos186 import transform
    from local142 import registered
    from textura71 import SCALE
    from trayectoria306 import trace

    from registro313 import rays, windows
    from tejido312 import associate, previous

    path = BANK / "reto/clips" / (r["key"] + ".mp4")
    record = {k: r[k] for k in ("seed", "key", "T")}

    def skip(reason):
        return (dict(record, status=reason), None)

    trial = windows(path)
    if trial is None:
        return skip("retiro")
    frames, hold, onset = trial
    pre = previous(frames[0], hold)
    if pre is None:
        return skip("contacto")
    post = associate(pre, frames[1])
    end = associate(post, frames[-1]) if post is not None else None
    if end is None:
        return skip("asociación")
    change = estimate(frames, hold)
    if change is None:
        return skip("huella")
    profiles = {}
    centers = {}
    for name, source in [
        ("base", pre),
        ("print", replace(pre, center=pre.center + change)),
    ]:
        view = rays(frames, source, post, end)
        if view is None:
            return skip(name)
        raw, _, xy = view
        centers[name] = xy[0, 0]
        profiles[name] = raw[0]
    with trace() as old:
        raw, start = registered(path)
    if raw is None:
        return skip("previous")
    assert abs(start - onset) < 1e-6
    centers["previous"] = old["zones"][0, 0, :2]
    profiles["previous"] = raw
    x = transform(detail(np.stack([profiles[k] for k in MODES])))
    # La posición del simulador se consulta al finalizar los tres registros.
    goal = (np.asarray(r["xy"][0]) + 0.5) * SCALE - 0.5
    for k in MODES:
        record[k + "Offset"] = float(np.linalg.norm(centers[k] - goal))
    return dict(record, status="ok"), x


def export():
    from extraer314 import init
    from sello316 import verify
    from senal315 import predict

    verify()
    rows = json.loads((BANK / "reto.json").read_text())
    jobs = [r for r in rows if r["arm90"] == "movimiento"]
    assert len(jobs) == 192
    assert len({r["seed"] for r in jobs}) == 96
    keep = []
    raw = []
    out = []
    init()
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for i, (r, x) in enumerate(pool.map(run, jobs), 1):
            out.append(r)
            if x is not None:
                keep.append(r)
                raw.append(x)
            if i % 32 == 0:
                print(i, len(keep), flush=True)
    pred = predict(np.concatenate(raw)).reshape(len(keep), 3, 8, 6)
    for r, z in zip(keep, pred, strict=True):
        for k, v in zip(MODES, z, strict=True):
            r[k + "Time"] = np.median(v[:, 1])
            r[k + "Score"] = np.mean(v[:, 0])
    verify()
    with DATA.open("w", newline="") as f:
        w = csv.DictWriter(
            f, sorted(set().union(*(r.keys() for r in out))), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(out)


def audit():
    with DATA.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["key"] for r in rows}) == 192
    matched = [r for r in rows if r["status"] == "ok"]
    p = [r for r in matched if r["T"]]
    n = [r for r in matched if not r["T"]]
    assert p and n
    results = {
        "n": len(rows),
        "available": len(matched),
        "hands": len({r["seed"] for r in matched}),
        "positive": len(p),
        "control": len(n),
    }
    for m in MODES:
        errors = np.array([abs(float(r[m + "Time"]) - float(r["T"])) for r in p])
        scores = np.array([float(r[m + "Score"]) for r in n])
        offsets = [float(r[m + "Offset"]) for r in matched]
        results[m] = {
            "offset": float(np.median(offsets)),
            "mae": float(errors.mean()),
            "hits": int((errors < 0.5).sum()),
            "over95": int((scores > 0.95).sum()),
            "large": int((errors >= 1).sum()),
        }
    print(results)
    (ROOT / "Transferencia317.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
