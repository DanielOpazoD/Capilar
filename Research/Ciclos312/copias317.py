"""Regenerar las copias históricas con sus codificadores y verificar muestras de RGB y calidad."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from rutas317 import BUILD, KEY

DEST = BUILD / "ciclos312/copias"
MODES = {
    "copias299": ("neutral", "moving", "placebo", "local", "ramp"),
    "copias305": ("neutral", "warm", "cool", "spot"),
    "copias311": ("neutra", "entera", "fraccion", "deforma"),
}


def path_for(series, key, mode):
    if mode not in MODES.get(series, ()) or not KEY.fullmatch(key):
        raise ValueError("Copia desconocida")
    return DEST / series / f"{key}-{mode}.mp4"


def sources():
    import mecanica307
    import optica299
    import optica305

    for series, module in (("copias299", optica299), ("copias305", optica305)):
        for source, start, mode in module.jobs():
            yield series, source, mode, start, module.DEST
    for group, seed in mecanica307.jobs():
        folder = mecanica307.BASE / group / "reto"
        for row in json.loads((folder / f"{seed}.json").read_text())[:2]:
            source = folder / "clips" / (row["key"] + ".mp4")
            for mode in mecanica307.MODES:
                yield "copias311", source, mode, row, mecanica307.DEST


def tasks(selection=None):
    sampled = set()
    seen = set()
    work = []
    for series, src, mode, plan, folder in sources():
        dst = path_for(series, src.stem, mode)
        ref = folder / (dst.stem + ".npz")
        if dst in seen or not src.is_file() or not ref.is_file():
            raise ValueError(dst)
        seen.add(dst)
        pair = (series, mode)
        check = False
        if pair not in sampled:
            with np.load(ref, allow_pickle=False) as f:
                if "raw" in f:
                    sampled.add(pair)
                    check = True
        work.append((series, src, mode, plan, ref if check else None))
    if len(seen) != 1056 or len(sampled) != sum(map(len, MODES.values())):
        raise ValueError("Faltan copias o modos con muestra de control")
    if selection is not None:
        requested = {
            path_for(series, key, mode)
            for series, modes in selection.items()
            for mode, keys in modes.items()
            for key in keys
        }
        if not requested <= seen:
            raise ValueError("La selección contiene vistas desconocidas")
        work = [
            item
            for item in work
            if item[-1] or path_for(item[0], item[1].stem, item[2]) in requested
        ]
    return sorted(work, key=lambda item: (item[-1] is None, item[0] != "copias311"))


def render(series, src, mode, plan, folder):
    dst = folder / "vista.mp4"
    if series == "copias311":
        from mecanica307 import copies

        copies({mode: dst}, src, plan)
    else:
        if series == "copias299":
            import optica299 as module
        else:
            import optica305 as module

        def capture(path):
            # Conservar el MP4 antes de que el proceso histórico borre su carpeta temporal.
            path.replace(dst)
            return {}

        with (
            patch.object(module, "DEST", folder),
            patch.object(module, "extract", capture),
        ):
            module.process((src, plan, mode))
    if not dst.stat().st_size:
        raise ValueError("MP4 vacío")
    return dst


def verify(video, ref):
    from local142 import registered

    raw, _ = registered(video)
    with np.load(ref, allow_pickle=False) as f:
        np.testing.assert_array_equal(raw, f["raw"][0])


def init():
    import cv2 as cv
    import torch

    cv.setNumThreads(1)
    torch.set_num_threads(1)


def work(item):
    series, src, mode, plan, ref = item
    dst = path_for(series, src.stem, mode)
    if dst.exists():
        if not dst.stat().st_size:
            raise ValueError(dst)
        if ref:
            verify(dst, ref)
        return dst
    with TemporaryDirectory(dir=dst.parent) as td:
        video = render(series, src, mode, plan, Path(td))
        if ref:
            verify(video, ref)
        video.replace(dst)
    return dst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--seleccion",
        type=Path,
        help="JSON por serie y modo con las claves requeridas. Incluye una muestra por modo.",
    )
    selection = parser.parse_args().seleccion
    for name in MODES:
        (DEST / name).mkdir(parents=True, exist_ok=True)
    jobs = tasks(json.loads(selection.read_text()) if selection else None)
    print("MP4 a verificar o regenerar", len(jobs), flush=True)
    with ProcessPoolExecutor(max_workers=2, initializer=init) as pool:
        for i, (dst, job) in enumerate(zip(pool.map(work, jobs), jobs, strict=True), 1):
            if job[-1] is not None:
                print("Muestra idéntica", dst.parent.name, dst.name, flush=True)
            if i % 12 == 0 or i == len(jobs):
                print(i, len(jobs), flush=True)


if __name__ == "__main__":
    main()
