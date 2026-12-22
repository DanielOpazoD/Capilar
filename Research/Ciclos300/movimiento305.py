"""Intervención exploratoria con el movimiento programado. No se usa en el lector."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos300"
FILE = ROOT / "Movimiento305.csv"
NAMES = ("quieto", "movimiento", "inverso", "doble")
METRICS = ("prob", "date", "tail")


def affine(p, i, w, h):
    # Misma traslación, rotación y escala que en estres90.paths, en píxeles nativos.
    import cv2 as cv

    z = max(0.0, i / 30 - p["cameraStart"])
    fade = 1.0 - np.exp(-z / 0.34)
    phase = 2 * np.pi * z / p["motionPeriod"] + p["motionPhase"]
    matrix = cv.getRotationMatrix2D(
        ((w - 1) * 0.5, (h - 1) * 0.5),
        p["roll"] * fade * np.sin(phase),
        1 + p["zoom"] * fade * np.sin(0.72 * phase + 0.64),
    )
    matrix[:, 2] += (
        p["drift"]
        * (w / 90)
        * fade
        * np.array([np.sin(0.89 * phase), 0.7 * np.cos(1.21 * phase)])
    )
    return matrix.astype("f")


class FrameReader:
    def __init__(self, source, meta, double):
        self.source = source
        self.meta = meta
        self.double = double
        self.i = -round(meta["start"] * 30) - 1

    def __getattr__(self, k):
        return getattr(self.source, k)

    def read(self):
        import cv2 as cv

        ok, im = self.source.read()
        self.i += 1
        if ok and 0 < self.i <= 300:
            h, w = im.shape[:2]
            m = affine(self.meta["schedule90"], self.i, w, h)
            if self.double:
                im = cv.warpAffine(im, m, (w, h), borderMode=cv.BORDER_REPLICATE)
            im = cv.warpAffine(
                im,
                m,
                (w, h),
                flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP,
                borderMode=cv.BORDER_REPLICATE,
            )
        return ok, im


def run(item):
    import atlas80 as atlas
    import cv2 as cv
    import torch
    from atlas181 import detail
    from datos186 import transform
    from previo80 import engine

    from senales301 import signals

    torch.set_num_threads(1)
    cv.setNumThreads(1)
    seed, j = item
    root = CACHE / "examen/reto"
    records = json.loads((root / (str(seed) + ".json")).read_text())
    a, b = records[j], records[j + 4]
    assert (
        a["arm90"] == "limpio"
        and b["arm90"] == "movimiento"
        and a["fps"] == b["fps"] == 30
    )
    assert a["T"] == b["T"] and a["start"] == b["start"]
    paths = [root / "clips" / (r["key"] + ".mp4") for r in (a, b)]
    record = {
        "seed": seed,
        "slot": j,
        "key": b["key"],
        "T": a["T"],
        "contrast": a["tissue81"],
    }
    obs = []
    for path in paths:
        t, x = atlas.decode(path)
        seg = atlas.segment(t, x)
        if isinstance(seg, str):
            return record
        z, q = atlas.run(engine().tracker, x[seg["ids"]][None])
        p = atlas.points(t, x, seg, z[0], q[0])
        if isinstance(p, str):
            return record
        obs.append(atlas.extract(path, seg, p))
        if path == paths[0]:
            reference = (seg, p)
    # Usar la geometría inicial y el reloj de la toma quieta en ambas intervenciones.
    # Se repite el registro local en cada ventana. No se transfiere la fecha de referencia.
    for path, double in [(paths[1], False), (paths[0], True)]:
        cap = cv.VideoCapture(str(path))
        with patch.object(cv, "VideoCapture", return_value=FrameReader(cap, b, double)):
            obs.append(atlas.extract(path, *reference))
    result = signals(transform(detail(np.stack(obs))))
    for k in METRICS:
        for name, v in zip(NAMES, result[k], strict=True):
            record[k + "_" + name] = float(v)
    return record


def export():
    from sello304 import verify

    verify()
    expected = {
        r["key"]: r for r in json.loads((CACHE / "resultados/examen.json").read_text())
    }
    items = [
        (25100001 + group * 12 + i, j)
        for group in range(4)
        for i in range(6)
        for j in (0, 1)
    ]
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(run, items))
    for row in rows:
        if "prob_movimiento" not in row:
            continue
        original = expected[row["key"]]
        if original.get("prob") is not None:
            for k in METRICS:
                assert abs(row[k + "_movimiento"] - original[k]) < 0.0001
    with FILE.open("w") as f:
        fields = ["seed", "slot", "key", "T", "contrast"] + [
            k + "_" + n for k in METRICS for n in NAMES
        ]
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    verify()


def summary():
    with FILE.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 48 and len({r["seed"] for r in rows}) == 24
    results = {}
    for j in (0, 1):
        selected = [r for r in rows if int(r["slot"]) == j and r["prob_inverso"]]
        k = "prob" if j else "date"
        values = np.array([[float(r[k + "_" + n]) for n in NAMES] for r in selected])
        a = {
            "usable": len(selected),
            "meanAbsChange": dict(
                zip(NAMES, np.mean(abs(values - values[:, 0:1]), 0).tolist())
            ),
        }
        if j:
            a["above95"] = dict(zip(NAMES, np.sum(values > 0.95, 0).tolist()))
        else:
            truth = np.array([float(r["T"]) for r in selected])
            a["mae"] = dict(
                zip(NAMES, np.mean(abs(values - truth[:, None]), 0).tolist())
            )
        results["controls" if j else "positive"] = a
    (ROOT / "Movimiento305.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    print(results)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar aserciones")
    if "--exportar" in sys.argv:
        export()
    summary()
