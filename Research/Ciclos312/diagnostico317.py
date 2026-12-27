"""Solo evaluación. Trayectoria programada y registro obtenido de una toma."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1] / "build"
TABLE = ROOT / "Anatomia317.csv"


def jobs(banks):
    for bank in banks:
        directory = BASE / (
            "ciclos312/" + bank if bank != "caso311" else "ciclos306/frontera"
        )
        chosen = {0.1: 0, 0.5: 0, 1.1: 0}
        rows = json.loads((directory / "reto.json").read_text())
        for j in range(0, len(rows), 8):
            group = rows[j : j + 8]
            t = group[0]["schedule90"]["cameraStart"]
            if bank == "caso311":
                if group[0]["seed"] != 26306031:
                    continue
            elif chosen[t] >= 4:
                continue
            else:
                chosen[t] += 1
            for i in (0, 1, 4, 5):
                r = group[i]
                yield bank, directory / "reto/clips" / (r["key"] + ".mp4"), r
        if bank != "caso311":
            assert set(chosen.values()) == {4}


def physical(path, r, frames, onset):
    import cv2 as cv
    from atlas80 import locations
    from textura71 import patch
    from trayectorias311 import predicted

    points = np.array(r["xy"], dtype="f")
    base = locations({"origin": points[0], "xy": np.broadcast_to(points, (52, 13, 2))})[
        0
    ]
    xy = np.repeat(base[None], 39, 0)
    if r["motion90"]:
        cap = cv.VideoCapture(str(path))
        wh = int(cap.get(3)), int(cap.get(4))
        cap.release()
        xy[1:] += predicted(xy[1:], wh, onset, r["start"], r["schedule90"], "camara")
    # Control experimental. Calidad de registro constante en la trayectoria impuesta.
    raw = np.ones((39, 150, 4), "f")
    for i, im in enumerate(frames):
        rgb = cv.GaussianBlur(im, (5, 5), 0.95)[:, :, ::-1].copy()
        raw[i, :, :3] = patch(rgb, xy[i])
    return xy, raw


def measure(job):
    from atlas181 import detail
    from datos186 import transform
    from local142 import registered
    from trayectoria306 import trace

    from extraer314 import run
    from registro313 import windows

    bank, path, r = job
    result = {
        "bank": bank,
        "key": r["key"],
        "seed": r["seed"],
        "T": r["T"],
        "arm": r["arm90"],
        "start": r["schedule90"]["cameraStart"],
    }
    w = windows(path)
    if w is None:
        return dict(**result, reason="segmento"), {}
    frames, _, onset = w
    xy, raw = physical(path, r, frames, onset)
    views = {}
    with trace() as log:
        prev, first = registered(path)
    if prev is not None:
        assert abs(first - onset) < 1e-6
        views["prev"] = transform(detail(prev[None]))[0]
        # Conservar la calidad de la misma toma para aislar el cambio de posiciones.
        raw[:, :, 3] = prev[:, :, 3]
        result["oldOffset"] = float(np.linalg.norm(log["zones"][0, 0, :2] - xy[0, 0]))
    views["known"] = transform(detail(raw[None]))[0]
    with np.load(run(path)) as f:
        result["reason"] = str(f["reason"])
        if result["reason"] == "ok":
            assert abs(float(f["onset"]) - onset) < 1e-6
            coords = f["xy"]
            delta = coords - xy[:, :13]
            result.update(
                offset=float(np.linalg.norm(delta[0, 0])),
                distance=float(np.median(np.linalg.norm(delta[1:], axis=-1))),
                drift=float(np.median(np.linalg.norm(delta[1:] - delta[0], axis=-1))),
                radius=float(f["radius"]),
                loop=float(f["loop"]),
                apart=float(f["apart"]),
            )
            views["tracked"] = f["views"][0]
    return result, views


def export(banks, target):
    from extraer314 import init
    from sello316 import verify
    from senal315 import predict

    verify()
    init()
    with ProcessPoolExecutor(2, initializer=init) as pool:
        results = list(pool.map(measure, jobs(banks)))
    rows = [r for r, v in results]
    for name in ("prev", "tracked", "known"):
        keep = [i for i, (_, v) in enumerate(results) if name in v]
        a = predict(np.stack([results[i][1][name] for i in keep]))
        for i, z in zip(keep, a, strict=True):
            rows[i].update(
                {
                    name + "P": z[:, 0].mean(),
                    name + "T": np.median(z[:, 1]),
                    name + "D": np.median(z[:, 2]),
                }
            )
    verify()
    with target.open("w", newline="") as f:
        w = csv.DictWriter(
            f, sorted(set().union(*(r.keys() for r in rows))), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def audit():
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["key"] for r in rows}) == 148
    primary = [r for r in rows if r["bank"] != "caso311"]
    result = {"case": [r for r in rows if r["bank"] == "caso311"]}
    for name in ("limpio", "movimiento", "0.1", "0.5", "1.1"):
        group = [
            r
            for r in primary
            if r["arm"] == name or (r["arm"] == "movimiento" and r["start"] == name)
        ]
        matched = [r for r in group if r["trackedP"] and r["prevP"]]
        assert len(group) == (72 if name in ("limpio", "movimiento") else 24)
        out = {"n": len(group), "matched": len(matched)}
        for col in ["oldOffset", "offset", "distance", "drift", "loop", "apart"]:
            values = [float(r[col]) for r in matched]
            out[col] = float(np.median(values)) if values else None
        positives = [r for r in matched if r["T"]]
        controls = [r for r in matched if not r["T"]]
        out.update(positives=len(positives), controls=len(controls))
        for k in ("prev", "tracked", "known"):
            errors = [abs(float(r["T"]) - float(r[k + "T"])) for r in positives]
            out[k] = {
                "mae": float(np.mean(errors)) if errors else None,
                "hits": sum(e < 0.5 for e in errors),
                "highNeg": sum(float(r[k + "P"]) > 0.95 for r in controls),
            }
        result[name] = out
        print(name, out)
    (ROOT / "Anatomia317.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    banks = ["examen", "confirmacion", "frontera", "caso311"]
    if "--serie" in sys.argv:
        key = sys.argv[-1]
        if key not in banks:
            raise ValueError(key)
        export([key], BASE / "ciclos312" / (key + ".csv"))
        sys.exit()
    if "--exportar" in sys.argv:
        export(banks, TABLE)
    if "--juntar" in sys.argv:
        data = []
        for k in banks:
            with (BASE / "ciclos312" / (k + ".csv")).open() as f:
                data.extend(csv.DictReader(f))
        with TABLE.open("w", newline="") as f:
            writer = csv.DictWriter(
                f, sorted(set().union(*(r.keys() for r in data))), lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(data)
    audit()
