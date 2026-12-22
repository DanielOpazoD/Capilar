"""Localizar MP4 sintéticos por clave. El lector solo recibe la ruta de la toma."""

import json
import re
from pathlib import Path

import numpy as np

BUILD = Path(__file__).resolve().parents[2] / "build"
DEV = (149, 155, 161, 167)
KEY = re.compile("[a-f0-9]{24}")


def _path(folder, key):
    if not KEY.fullmatch(key):
        raise ValueError("Clave de toma inválida")
    path = folder / (key + ".mp4")
    return path if path.is_file() else None


def development_paths(a=None, hands=None):
    """Orden de explorar303.data(). Se puede verificar además contra a y hands en memoria."""
    with np.load(BUILD / "ciclos258/dev.npz", allow_pickle=False) as dev:
        seeds = dev["seed"]
        groups = dev["campaign"]
        if a is not None:
            np.testing.assert_array_equal(a["g"], groups)
            np.testing.assert_array_equal(a["profile"], dev["profile"])
        if hands is not None:
            np.testing.assert_array_equal(hands, seeds)
    paths = []
    used = set()
    for k in DEV:
        home = BUILD / f"ciclos{k - 5}"
        start = len(paths)
        with np.load(BUILD / f"ciclos180/celdas{k}.npz", allow_pickle=False) as cells:
            keys = cells["keys"]
            ids = cells["seed"]
        end = start + len(keys)
        np.testing.assert_array_equal(groups[start:end], np.full(len(keys), k))
        np.testing.assert_array_equal(seeds[start:end], ids)
        for bank in (str(k), "deriva", "estres"):
            folder = home / bank
            for item in json.loads((folder / "registros.json").read_text()):
                if item["idx"] is None:
                    continue
                i = len(paths)
                group = item["group"]
                key = item["key"]
                if (
                    group not in ("prueba", "testigo", "reto")
                    or i >= end
                    or key != keys[i - start]
                    or item["seed"] != seeds[i]
                    or key in used
                ):
                    raise ValueError(f"Correspondencia de desarrollo inválida en {i}")
                used.add(key)
                paths.append(_path(folder / group / "clips", key))
        if len(paths) != end:
            raise ValueError(f"Campaña incompleta en {k}")
    if len(paths) != len(seeds):
        raise ValueError("Desarrollo incompleto")
    return paths


def _archive_folders(name):
    """Las variantes fina, frontera y fuerte reutilizaron claves entre sí."""
    trial = re.fullmatch(r"(examen|confirmacion|frontera)(293|299|305|311)", name)
    if trial and name != "frontera293":
        part, number = trial.groups()
        return [BUILD / f"ciclos{int(number) - 5}" / part / "reto/clips"]
    if name == "185":
        return [BUILD / "ciclos180/contraste/reto/clips"]
    stress = re.fullmatch(r"(215|221)(fina|frontera|fuerte)", name)
    if stress:
        number, part = stress.groups()
        return [BUILD / f"ciclos{int(number) - 5}" / part / "reto/clips"]
    banks = ("173", "deriva", "estres")
    if name in ("extra", "mas"):
        home = BUILD / ("ciclos228" if name == "extra" else "ciclos234") / "extra"
        banks = ("173", "estres")
    elif name in ("203", "209", "215", "221", "227", "233"):
        home = BUILD / f"ciclos{int(name) - 5}" / "banco"
    elif name in banks:
        home = BUILD / "ciclos234/banco"
        banks = (name,)
    elif re.fullmatch(r"[EXYQJLNP](173|deriva|estres)", name):
        index = "EXYQJLNP".index(name[0])
        home = BUILD / f"ciclos{240 + 6 * index}" / "banco"
        banks = (name[1:],)
    elif re.fullmatch(r"[ZVUKMOR]estres", name):
        index = "ZVUKMOR".index(name[0])
        home = BUILD / f"ciclos{246 + 6 * index}" / "confirmacion/banco"
        banks = ("estres",)
    else:
        raise ValueError(f"Serie histórica desconocida {name!r}")
    return [
        home / bank / part / "clips"
        for bank in banks
        for part in (("prueba", "testigo") if bank == "173" else ("reto",))
    ]


def archive_paths(name, keys):
    """Preserva el orden solicitado, incluidos duplicados y MP4 ausentes."""
    folders = _archive_folders(name)
    out = []
    for key in keys:
        matches = [path for d in folders if (path := _path(d, key)) is not None]
        if len(matches) > 1:
            raise ValueError(f"MP4 ambiguo en {name} para {key}")
        out.append(matches[0] if matches else None)
    return out
