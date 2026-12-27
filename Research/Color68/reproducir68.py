"""Reabrir los MP4 y medir con el adaptador sin matrices de inferencia guardadas."""

import sys
import time

import cv2 as cv
import torch
from banco67 import ROOT as OLD
from relevo67 import read
from trayectoria67 import clock

from banco68 import ROOT, TEST, decode, samples, save, sha
from lector68 import Lector68


def replay(name, engine, all_cases):
    t = time.monotonic()
    rows = read(ROOT / f"{name}-lecturas.json")
    prior = read(ROOT / f"{name}-previo.json")
    meta = read(ROOT / f"{name}.json")
    mismatches = []
    kept = 0
    added = 0
    checked = 0
    maximum = 0.0
    prefix = 0
    for r, b, y in zip(rows, prior, meta, strict=True):
        assert r["key"] == b["key"] == y["key"]
        event = b["event"]
        if event is not None:
            assert engine.candidato(None, None, previo=event) is event
            kept += 1
            if not all_cases:
                continue
        if not all_cases and not r["new"]:
            continue
        root = OLD / y["source"] if name in ("historico", "desarrollo67") else ROOT / name
        path = root / "clips" / (r["key"] + ".mp4")
        assert sha(path) == r["sha"]
        stream = cv.VideoCapture(str(path))
        assert stream.isOpened()
        fps = stream.get(cv.CAP_PROP_FPS)
        count = int(stream.get(cv.CAP_PROP_FRAME_COUNT))
        stream.release()
        x = decode(path, samples(fps, count))
        at = clock(len(x), fps)
        single = engine.candidato(x, at, previo=event)
        checked += 1
        expected = r["color"]["seconds"]
        if (single is None) != (expected is None):
            mismatches.append(r["key"])
            continue
        if single is not None:
            err = max(
                abs(single["t90"] - expected),
                abs(single["onset"] - r["onset"]),
                abs(single["at"] - r["at"]),
            )
            maximum = max(maximum, err)
            if err >= 0.001:
                mismatches.append(r["key"])
        if r["new"]:
            added += 1
            # Cortar el propio archivo en el último fotograma del que depende la propuesta.
            last = round(r["at"] * fps) + 1
            assert last <= count
            cut = decode(path, samples(fps, last))
            rt = clock(len(cut), fps)
            assert abs(rt[-1] - r["at"]) < 1.0e-6
            e = engine.candidato(cut, rt, previo=None)
            if e is None or abs(e["t90"] - expected) >= 0.001:
                mismatches.append(r["key"] + "-prefijo")
            elif engine.candidato(cut[:-1], rt[:-1], previo=None) is not None:
                mismatches.append(r["key"] + "-temprano")
            else:
                prefix += 1
    result = dict(
        kept=kept,
        decoded=checked,
        added=added,
        samePrefix=prefix,
        mismatches=mismatches,
        maximum=maximum,
        seconds=time.monotonic() - t,
    )
    save(ROOT / f"{name}-reproduccion.json", result)
    print(name, result, flush=True)


if __name__ == "__main__":
    torch.set_num_threads(3)
    cv.setNumThreads(1)
    engine = Lector68()
    for name in sys.argv[1:]:
        replay(name, engine, name in TEST)
