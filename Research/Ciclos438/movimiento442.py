"""Diagnóstico posterior al examen. Solo cuadros y retirada detectada para cada señal."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Movimiento442.csv"


def evidence(y):
    # Para traslación de un borde hay cambios de signo opuesto en distintas regiones.
    delta = np.diff(y.astype(float), axis=0)
    variation = np.abs(delta).mean((1, 2))
    average = delta.mean((1, 2))
    cancel = variation - np.abs(average)
    # Contraste de intervalo largo. Una traslación lenta puede desaparecer en diferencias vecinas.
    rel = y.astype(float) - np.median(y[:4], axis=0)
    change = np.abs(rel).mean((1, 2)) - np.abs(rel.mean((1, 2)))
    return {
        "wide": float(np.quantile(change, 0.90)),
        "surge": float(np.quantile(cancel, 0.95)),
        "cancel": float(np.median(cancel)),
        "variation": float(np.median(variation)),
        "ratio": float(cancel.sum() / max(variation.sum(), 1e-6)),
        "darkening": float(y[:4].mean() - y[-4:].mean()),
    }


def measure(args):
    import cv2 as cv

    from banco442 import ROOT

    cv.setNumThreads(1)
    key, at = args
    cap = cv.VideoCapture(
        str(ROOT / "clips" / (key + ".mp4")), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1]
    )
    try:
        fps = cap.get(cv.CAP_PROP_FPS)
        assert cap.isOpened() and fps > 0
        frames = {round((at + s) * fps) for s in np.arange(1, 9.51, 0.25)}
        images = []
        for i in range(max(frames) + 1):
            assert cap.grab()
            if i in frames:
                ok, x = cap.retrieve()
                assert ok
                images.append(
                    cv.resize(
                        cv.cvtColor(x, cv.COLOR_BGR2GRAY),
                        (48, 48),
                        interpolation=cv.INTER_AREA,
                    )
                )
        return {"key": key, **evidence(np.stack(images))}
    finally:
        cap.release()


def run(rows):
    with ProcessPoolExecutor(4) as pool, FILE.open("w") as f:
        for i, v in enumerate(
            pool.map(
                measure, [(r["key"], float(r["origin"])) for r in rows], chunksize=5
            )
        ):
            if not i:
                writer = csv.DictWriter(f, fieldnames=list(v), lineterminator="\n")
                writer.writeheader()
            writer.writerow(v)
            if (i + 1) % 120 == 0:
                print(i + 1, flush=True)


def report(rows):
    with FILE.open() as f:
        scores = {r["key"]: r for r in csv.DictReader(f)}
    assert len(scores) == len(rows) == 960
    a = json.loads((HERE / "Pixeles442b.json").read_text())["interventions"]["pairs"]
    result = {}
    for axis, terms in [
        ("light", ["darkening"]),
        ("motion", ["cancel", "ratio", "variation", "wide", "surge"]),
    ]:
        ids = [p for p in a if p["axis"] == axis and p["case"] != "nula"]
        for k in terms:
            diff = np.array(
                [float(scores[p["b"]][k]) - float(scores[p["a"]][k]) for p in ids]
            )
            result[k] = {
                "n": len(ids),
                "wins": int((diff > 0).sum()),
                "ties": int((diff == 0).sum()),
                "median_difference": float(np.median(diff)),
            }
    print(result)
    (HERE / "Movimiento442.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    with (HERE / "Evaluacion442.csv").open() as f:
        rr = list(csv.DictReader(f))
    if "--extraer" in sys.argv:
        run(rr)
    report(rr)
