"""Repetir solo segmentación y control de visibilidad en MP4 sin perfil de entrada.

No se llama a los lectores de T90. No se consultan etiquetas, predicciones de T90 ni
archivos de decisiones. El origen del perfil es la marca de segmentación.
"""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from time import sleep

import cv2 as cv
import numpy as np
import torch

from inferir67 import load, run
from reposo69 import decode, points, segment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build" / "ciclos108"
BANKS = tuple(str(i) for i in (109, 110, 111, 113)) + ("deriva", "estres")


@lru_cache(maxsize=1)
def tracker():
    return [load(i, "cpu") for i in range(3)]


def diagnose(path):
    t, x = decode(path)
    seg = segment(t, x)
    if isinstance(seg, str):
        return "segmentación", seg, {}
    # Solo el rastreador anatómico del extractor. No iniciar lectores ni votar el cruce.
    z, q = run(tracker(), x[seg["ids"]][None])
    reason = points(t, x, seg, z[0], q[0], hz=30)
    if isinstance(reason, str):
        # Comparar el número de muestras de reposo con los requisitos de points.
        visible = z[0, :, :, :, 2].mean(0).mean(1) > 0.55
        rest = dict(
            baselineFrames=int(np.count_nonzero(t <= seg["before"])),
            visibleSamples=int(visible[:4].sum()),
            visibleAfter=int(visible[15:].sum()),
            samplesAfter=len(visible[15:]),
        )
        if reason == "reposo oculto":
            assert rest["baselineFrames"] < 6 or rest["visibleSamples"] < 3
        if reason == "tejido perdido":
            assert rest["visibleAfter"] / rest["samplesAfter"] < 0.9
        return "seguimiento", reason, rest
    raise AssertionError(
        "La ausencia del perfil no se reproduce con el extractor original."
    )


def audit(bank):
    root = ROOT / bank
    groups = ("reto",) if bank in ("estres", "deriva") else ("prueba", "testigo")
    missing = []
    n = 0
    for group in groups:
        for row in json.loads((root / (group + ".json")).read_text()):
            with np.load(root / "raw" / (row["key"] + ".npz"), allow_pickle=False) as f:
                assert f["digest"].item() == row["sha"]
                n += 1
                if f["x"].size:
                    continue
                assert float(f["start"]) == -1
            path = root / group / "clips" / (row["key"] + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == row["sha"]
            stage, reason, extra = diagnose(path)
            missing.append(
                dict(
                    seed=row["seed"],
                    slot=row["index82"],
                    stage=stage,
                    reason=reason,
                    **extra,
                )
            )
    return dict(
        total=n,
        missing=len(missing),
        hands=len({r["seed"] for r in missing}),
        byStage=dict(Counter(r["stage"] for r in missing)),
        byReason=dict(Counter(r["reason"] for r in missing)),
        cases=missing,
    )


def main():
    if not __debug__:
        raise RuntimeError("No usar -O")
    parser = argparse.ArgumentParser()
    parser.add_argument("--wait", action="store_true")
    parser.add_argument(
        "--repeat",
        action="store_true",
        help="Contrastar contra la auditoría básica de las mismas tomas.",
    )
    opt = parser.parse_args()
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    results = {}
    remaining = list(BANKS)
    while remaining:
        for bank in remaining.copy():
            if not (ROOT / bank / "ready.json").exists():
                if not opt.wait:
                    raise FileNotFoundError(bank)
                continue
            out = audit(bank)
            results[bank] = out
            print(bank, out["total"], out["hands"], out["byReason"], flush=True)
            remaining.remove(bank)
        if remaining:
            sleep(6)
    if opt.repeat:
        previous = json.loads((HERE / "Ausencias.json").read_text())
        for k, r in results.items():
            assert previous[k]["byReason"] == r["byReason"] and len(
                previous[k]["cases"]
            ) == len(r["cases"])
            for a, b in zip(previous[k]["cases"], r["cases"], strict=True):
                assert all(a[key] == b[key] for key in a)
    (HERE / "Ausencias.json").write_text(
        json.dumps(
            {k: results[k] for k in BANKS},
            indent=1,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
