"""Ensayo de transferencia. Ni el mapa aplicado ni la etiqueta entran en el registro."""

import hashlib, json, sys
import cv2 as cv
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from fuentes230 import HERE, clips, palms, ANCHORS, RADIUS, WIDTH, HEIGHT
from escenas230 import sequence, highres, recode, CASES, CONTROL

sys.path.append(str(HERE.parents[1] / "Ciclos222/registro"))
from superficie224 import Tracker
from seguir230 import Reader


def fingerprint():
    names = [
        "fuentes230.py",
        "escenas230.py",
        "seguir230.py",
        "evaluar230.py",
        "Protocolo.md",
        "auditar230.py",
    ]
    return {k: hashlib.sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def score(q, m, truth, hidden):
    if q is None:
        return None
    errs = np.linalg.norm(q - truth, axis=1)
    return [
        round(float(errs.mean()), 6),
        round(float(errs[0]), 6),
        int(m.sum()),
        int(m[0]),
        int((m & hidden).sum()),
        round(float(errs[m].mean()), 6) if m.any() else None,
    ]


def estimate(reader, base, im):
    a = base.read(im)[0].get("elastica")
    p = reader.read(im)[0]
    n = reader.read(im, False)[0] if reader.crease is not None else p
    b = reader.combine(im, p, a)
    return dict(base=a, sinPliegue=reader.combine(im, n, a), nuevo=b)


def natural(clip):
    # Comparar la predicción sobre movimiento observado con la misma imagen
    # trasladada artificialmente. Esto mide consistencia, no error anatómico.
    ref = np.stack(
        [cv.resize(x, (WIDTH, HEIGHT), interpolation=cv.INTER_AREA) for x in clip]
    )
    reader = Reader(ref[0], ANCHORS)
    base = Tracker(ref[0], ANCHORS)
    rows = []
    for j, target in enumerate(ref[1:]):
        delta = np.array([(-1) ** j * 4.75, 3.25], dtype="f")
        mov = cv.warpAffine(
            target,
            np.column_stack([np.eye(2), delta]),
            (WIDTH, HEIGHT),
            borderMode=cv.BORDER_REFLECT_101,
        )
        a, b = [estimate(reader, base, v) for v in [target, mov]]
        d = {}
        for k in a:
            err = (
                None
                if a[k] is None or b[k] is None
                else round(
                    float(np.linalg.norm((b[k] - a[k]) - delta, axis=1).mean()), 6
                )
            )
            d[k] = [a[k] is not None, b[k] is not None, err]
        rows.append(d)
    return rows


def evaluate(job):
    cv.setNumThreads(1)
    seed, ref, alt, video = job
    if video:
        data, truth = highres(ref[0], alt[0], seed)
    else:
        a, truth = sequence(ref, alt, seed)
        data = dict(base=a, comprimido=recode(a))
    result = {}
    for codec, series in data.items():
        output = {}
        for case, frames in zip(CASES, series, strict=True):
            r = Reader(frames[0], ANCHORS)
            model = Tracker(frames[0], ANCHORS)
            values = []
            for j, frame in enumerate(frames[1:]):
                pred = estimate(r, model, frame)
                goal = ANCHORS if case == "luz" else truth[j]
                hidden = (
                    goal[:, 0] - goal[0, 0] > RADIUS * 0.62
                    if case == "parcial"
                    else np.zeros(13, bool)
                )
                d = {}
                for k, q in pred.items():
                    mask = r.visibility(frame, q) if k != "base" else np.ones(13, bool)
                    d[k] = (
                        None
                        if q is None
                        else True
                        if case in CONTROL
                        else score(q, mask, goal, hidden)
                    )
                values.append(d)
            output[case] = values
        result[codec] = output
    return dict(conditions=result, natural=natural(ref) if video else [])


def run(stage):
    dev = stage == "piloto"
    stamp = HERE / "Sello.json"
    if stage == "sellar":
        with stamp.open("x") as f:
            json.dump(fingerprint(), f, indent=1)
        return
    if not dev:
        assert stage in ("palmar", "video")
        assert json.loads(stamp.read_text()) == fingerprint()
    video = stage == "video"
    records = list(clips() if video else palms(dev))
    assert len(records) == (18 if video else 30 if dev else 40)
    offset = 20000 if dev else 25000 if video else 27000
    # Intercambiar tejido con otro recorte dentro de la misma partición.
    jobs = [
        (offset + i, r, records[(i + 1) % len(records)], video)
        for i, r in enumerate(records)
    ]
    results = []
    with ProcessPoolExecutor(2) as pool:
        for i, z in enumerate(pool.map(evaluate, jobs)):
            print(i + 1, flush=True)
            results.append(z)
    if not dev:
        assert json.loads(stamp.read_text()) == fingerprint()
    path = HERE / (stage + ".json")
    with path.open("x") as f:
        json.dump(results, f, allow_nan=False, separators=(",", ":"))


if __name__ == "__main__":
    run(sys.argv[1])
