"""Exploración de bordes opuestos del pulpejo. No altera la política del examen."""

import json
from pathlib import Path
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos156"
MARK = "trayectoria candidata"


def evidence(image, points):
    # El atlas entrega el eje transversal y longitudinal. Exigir contraste
    # contra el interior a izquierda y derecha en varias líneas paralelas.
    c = points[0]
    side = (points[5] - points[9]) / 2
    down = (points[7] - points[11]) / 2
    if np.linalg.norm(side) < 1:
        return 0.0
    # No replicar píxeles de los bordes del vídeo como contraste lateral.
    field = cv.GaussianBlur(image.astype("f"), (5, 5), 1.1)

    def at(p):
        return cv.remap(
            field,
            p.astype("f")[:, None, :],
            None,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_CONSTANT,
        )[:, 0]

    scores = []
    for shift in (-0.4, 0, 0.4):
        line = c + shift * down
        ref = np.median(at(line + np.array([-0.2, 0, 0.2])[:, None] * side), axis=0)
        for sign in (1, -1):
            path = line + np.arange(0.45, 3.01, 0.1)[:, None] * (side * sign)
            color = at(path)
            inner = (
                (path[:, 0] > 2)
                & (path[:, 0] < image.shape[1] - 3)
                & (path[:, 1] > 2)
                & (path[:, 1] < image.shape[0] - 3)
            )
            # Debe existir un cambio de nivel superior al ruido, sostenido
            # fuera del borde. Una transición suave sola no basta.
            change = np.linalg.norm(color[3:] - color[:-3], axis=1)
            diff = np.linalg.norm(color - ref, axis=1)
            value = np.minimum(change[:-2], np.minimum(diff[3:-2], diff[5:]))
            scores.append(float(np.max(np.where(inner[5:] & inner[:-5], value, 0))))
    return float(min(np.median(scores[::2]), np.median(scores[1::2])))


def frame(p, start, transform=lambda a: a):
    cap = cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        cap.set(cv.CAP_PROP_POS_MSEC, 1000 * (start + 0.5))
        ok, x = cap.read()
        assert ok and abs(cap.get(cv.CAP_PROP_POS_MSEC) / 1000 - start - 0.5) < 0.12
        return cv.resize(transform(x), (144, 256), interpolation=cv.INTER_AREA)
    finally:
        cap.release()


def public(p, transform):
    from encuadre160 import segment, run, points, engine

    cap = cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    frames = []
    t = []
    try:
        while cap.isOpened():
            ok, image = cap.read()
            if not ok:
                break
            stamp = cap.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not t:
                base = stamp
            stamp -= base
            if stamp >= 40:
                break
            assert not t or stamp > t[-1]
            if t and stamp - t[-1] < 0.03:
                continue
            t.append(stamp)
            frames.append(
                cv.resize(transform(image), (48, 80), interpolation=cv.INTER_AREA)
            )
    finally:
        cap.release()
    x = np.stack(frames)
    t = np.array(t)
    seg = segment(t, x)
    z, q = run(engine().tracker, x[seg["ids"]][None])
    info = points(t, x, seg, z[0], q[0])
    assert isinstance(info, dict)
    xy = (info["xy"][14] + 0.5) * np.array([3, 3.2]) - 0.5
    return evidence(frame(p, seg["start"], transform), xy)


def inspect():
    import torch
    from encuadre160 import fit, crop, available

    torch.set_num_threads(1)
    values = []
    for path, src, key in available():
        dest = CACHE / (key + ".position.json")
        if not dest.exists():
            continue
        for method, label in zip([fit, crop], json.loads(dest.read_text())):
            if label != MARK:
                continue
            target = CACHE / (key + "." + method.__name__ + ".edge")
            if not target.exists():
                target.write_text(str(public(path, method)))
            values.append(
                dict(
                    collection=src,
                    example=path.stem if src == "full" else None,
                    mode=method.__name__,
                    evidence=float(target.read_text()),
                )
            )
    print(values, flush=True)
    (CACHE / "publicEdge.json").write_text(json.dumps(values))


def synthetic():
    data = []
    for label in ["crf27", "rgb0"]:
        for path in sorted((CACHE / "registro").glob("*_" + label + ".npz")):
            key = path.name.split("_")[0]
            with np.load(path) as f:
                value = None
                if "start" in f.files:
                    folder = CACHE / (
                        "estres/reto/clips" if label == "crf27" else "codec/rgb0"
                    )
                    value = evidence(
                        frame(folder / (key + ".mp4"), float(f["start"])),
                        f["coords"][0, 0],
                    )
                data.append(dict(key=key, mode=label, evidence=value))
    assert len(data) == 384
    (CACHE / "simEdge.json").write_text(json.dumps(data))


def summary():
    matched = json.loads((CACHE / "publicEdge.json").read_text())
    tests = json.loads((CACHE / "simEdge.json").read_text())
    expose = json.loads((ROOT / "r160/Compatibilidad.json").read_text())
    assert len(matched) == sum(expose[k].get(MARK, 0) for k in ["fit", "crop"])
    result = dict(public=matched, byMinContrast={})
    for limit in (10, 20, 30, 40, 60):
        line = dict(public=sum(a["evidence"] >= limit for a in matched))
        for mode, name in [
            ("crf27", "r161/LecturasEstres.json"),
            ("rgb0", "r156/Lecturasrgb0.json"),
        ]:
            cases = {
                a["key"]: a["evidence"]
                for a in tests
                if a["mode"] == mode and a["evidence"] is not None
            }
            rows = [
                a for a in json.loads((ROOT / name).read_text()) if a["key"] in cases
            ]
            assert len(rows) == len(cases)
            rejected = [a for a in rows if cases[a["key"]] < limit]
            line[mode] = dict(
                registered=len(rows),
                removed=len(rejected),
                removedSignals=sum(a["T"] is not None for a in rejected),
                removedReadings=sum(bool(a["event"]) for a in rejected),
                removedHits=sum(
                    a["T"] is not None
                    and a["event"] is not None
                    and abs(a["T"] - a["event"]["t90"]) < 0.5
                    for a in rejected
                ),
            )
        result["byMinContrast"][limit] = line
    (ROOT / "r160/Contorno.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    import sys

    cv.setNumThreads(1)
    for cmd in sys.argv[1:]:
        {"public": inspect, "sim": synthetic, "final": summary}[cmd]()
