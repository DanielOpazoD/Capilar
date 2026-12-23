"""Auditoría local del color directo y del MOV de la misma toma. Sin leer un T90."""

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BANDS = ((7.0, 8.5), (8.5, 9.9))
DIRECT = "capilar-calibration-340"
FIXED = "capilar-fixed-406i"
FIELDS = ("cameraDelta", "movieDelta", "meanAbsoluteLoss")


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Campos duplicados")
    return obj


def validate(obj, schema=DIRECT):
    if (
        not isinstance(obj, dict)
        or obj.get("schema") != schema
        or obj.get("windowMS") != 250
    ):
        raise ValueError(
            "Se requiere la calibración temporal 340. El resumen 334 omite los bloques."
        )
    for k in ("pairs", "dropped", "skipped", "gaps"):
        if type(obj.get(k)) is not int or not 0 <= obj[k] <= 2**31 - 1:
            raise ValueError("Contador inválido")
    n = obj["pairs"]
    bins = obj.get("bins")
    if not (
        3 <= n <= 1200
        and obj["gaps"] < n
        and isinstance(bins, list)
        and 1 <= len(bins) <= 160 * 13
    ):
        raise ValueError("Número de cuadros o bloques incoherente")
    seen = set()
    counts = [0] * 13
    for b in bins:
        if not isinstance(b, dict) or any(
            type(b.get(k)) is not int for k in ("block", "zone", "count")
        ):
            raise ValueError("Datos de zona o de bloque ausentes")
        i, z, k = b["block"], b["zone"], b["count"]
        if not (0 <= i < 160 and 1 <= z <= 13 and 3 <= k <= n and (i, z) not in seen):
            raise ValueError("Bloque inválido o repetido")
        seen.add((i, z))
        counts[z - 1] += k
        if counts[z - 1] > n:
            raise ValueError("Más ventanas que pares disponibles")
        for name in FIELDS:
            val = b.get(name)
            if (
                not isinstance(val, list)
                or len(val) != 3
                or any(type(v) not in (int, float) or not -510 <= v <= 510 for v in val)
            ):
                raise ValueError("RGB inválido")
        x, y, d = (np.asarray(b[name], dtype=float) for name in FIELDS)
        # La media del error absoluto acota la diferencia de las medias.
        if (
            (np.abs(x) > 255).any()
            or (np.abs(y) > 255).any()
            or (d < 0).any()
            or (np.abs(x - y) > d + 0.00151).any()
        ):
            raise ValueError("Error absoluto incompatible con los cambios medios")
    return bins


def intervals(release, low, high, uncertainty):
    """Bloques enteros con margen para desfase de códec de 4 ms y ventanas de hasta 275 ms."""
    if not (
        math.isfinite(release)
        and math.isfinite(uncertainty)
        and 0 <= uncertainty <= release < 40
        and release + uncertainty < 40
    ):
        raise ValueError("Marca de retirada o incertidumbre incorrecta")
    # Dejar constancia si faltaría grabación para cubrir el intervalo.
    return [
        i
        for i in range(200)
        if i / 4 - 0.275 - 0.004 >= release + uncertainty + low
        and (i + 1) / 4 + 0.004 <= release - uncertainty + high
    ]


def deltas(b):
    x, y = (b[k] for k in FIELDS[:2])
    return x[0] - x[1], y[0] - y[1]


def summarize(bins, ids):
    # Una observación por bloque. Priorizar la misma región central.
    blocks = {k: [] for k in ids}
    for b in bins:
        if b["block"] in blocks:
            blocks[b["block"]].append(b)
    valid = []
    for group in blocks.values():
        if len(group) >= 7 and any(r["zone"] == 7 for r in group):
            valid.append(group)
    stats = {
        "blocks": len(ids),
        "used": len(valid),
        "cells": sum(map(len, blocks.values())),
        "possibleCells": len(ids) * 13,
        "complete": bool(ids and len(valid) == len(ids)),
        "center": sum(b["zone"] == 7 for g in blocks.values() for b in g),
    }
    if not valid:
        return stats
    values = np.array(
        [np.median([deltas(b) for b in group], axis=0) for group in valid]
    )
    camera, movie = values.T
    strong = np.abs(camera) >= (0.01 - 1e-12)

    def metrics(x, y):
        return {
            "directMedian": float(np.median(x)),
            "movieMedian": float(np.median(y)),
            "meanAbsoluteDifference": float(np.mean(np.abs(x - y))),
            "informative": int(strong.sum()),
            "reversed": int(np.sum(strong & (x * y < 0))),
            "nearZero": int(np.sum(strong & (np.abs(y) <= 0.10 * np.abs(x)))),
        }

    stats.update(metrics(camera, movie))
    return stats


def compare(obj, release, uncertainty=1 / 30, schema=DIRECT):
    bins = validate(obj, schema)
    bands = {
        str(lo): summarize(bins, intervals(release, lo, hi, uncertainty))
        for lo, hi in BANDS
    }
    return {
        "source": schema,
        "pairedFrames": obj["pairs"],
        "release": release,
        "uncertainty": uncertainty,
        "interruptions": any(obj[k] > 0 for k in ("dropped", "skipped", "gaps")),
        "bands": bands,
        "t90": None,
    }


def simplify162(meta, atlas):
    """Celdas ópticas fijas de 5 × 5. No hay seguimiento espacial en el archivo 162."""
    ta, tb = (
        np.asarray(meta[name], dtype=np.int64) for name in ("directUS", "decodedUS")
    )
    n = len(ta)
    if (
        n < 3
        or tb.shape != (n,)
        or atlas.shape != (2, n, 256, 144, 3)
        or np.any(np.abs(ta - tb) > 4000)
    ):
        raise ValueError("Dimensiones o sincronía incompatibles")
    if np.any(np.diff(ta) <= 0) or np.any(np.diff(tb) <= 0):
        raise ValueError("Tiempos sin orden estricto")
    grid = [
        (round(72 + 7.2 * x), round(128 + 7.2 * y))
        for y in range(-2, 3)
        for x in range(-2, 3)
        if x * x + y * y <= 4
    ]
    colors = np.stack(
        [
            atlas[:, :, y - 2 : y + 3, x - 2 : x + 3, :].mean(axis=(2, 3)) / 225
            for x, y in grid
        ],
        axis=2,
    )
    usable = ((colors > 3) & (colors < 252)).all(axis=(0, 3))
    cells = {}
    lo = 0
    for i in range(n):
        if i and max(ta[i] - ta[i - 1], tb[i] - tb[i - 1]) > 50000:
            lo = i
        if lo == i:
            continue
        j = lo + int(np.argmin(abs(ta[lo:i] - (ta[i] - 250000))))
        if max(abs(ta[i] - ta[j] - 250000), abs(tb[i] - tb[j] - 250000)) > 25000:
            continue
        block = int((ta[i] - ta[0]) // 250000)
        for zone in np.flatnonzero(usable[j : i + 1].all(axis=0)):
            x, y = colors[:, i, zone, :] - colors[:, j, zone, :]
            cells.setdefault((block, int(zone) + 1), []).append(
                np.stack((x, y, np.abs(x - y)))
            )
    bins = []
    for (i, z), group in cells.items():
        if len(group) >= 3:
            b = {"block": i, "zone": z, "count": len(group)}
            b.update(zip(FIELDS, np.mean(group, axis=0).tolist(), strict=True))
            bins.append(b)
    return {
        "schema": FIXED,
        "windowMS": 250,
        "pairs": n,
        **{k: meta[k] for k in ("gaps", "skipped", "dropped")},
        "bins": bins,
    }


def load162(path):
    # El importador anterior verifica la integridad, la pista H.264 y sus tiempos.
    sys.path.insert(0, str(HERE.parent / "Ciclos162/captura"))
    try:
        from importar162 import atlas, restore_movie
    finally:
        sys.path.pop(0)

    meta, data = atlas(path)
    with tempfile.TemporaryDirectory(prefix="capilar406i-") as directory:
        restore_movie(path, Path(directory) / "par.mov", meta)
    return simplify162(meta, data)


def unpaired(pts, release, uncertainty):
    """Comprobar solo la duración disponible en una película sin señal directa."""
    t = np.asarray(pts, dtype=float)
    if t.ndim != 1 or len(t) < 2 or not np.isfinite(t).all() or np.any(np.diff(t) <= 0):
        raise ValueError("Marcas de presentación inválidas")
    intervals(release, 7.0, 8.5, uncertainty)
    span = float(t[-1] - t[0])
    if release > span:
        raise ValueError("Marca fuera de la toma")
    return {
        "source": "mov",
        "pairedFrames": 0,
        "t90": None,
        "state": "Falta el perfil directo. La compresión original no puede medirse con un MOV aislado.",
        "supportedThrough8_5": span >= release + uncertainty + 8.5,
        "supportedThrough9_9": span >= release + uncertainty + 9.9,
    }


def inspect(path, release, uncertainty=1 / 30):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Se requiere un archivo regular")
    suffix = path.suffix.lower()
    if suffix == ".cap162":
        return compare(load162(path), release, uncertainty, FIXED)
    if suffix in (".mov", ".mp4"):
        raw = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-protocol_whitelist",
                "file",
                "-select_streams",
                "v:0",
                "-show_entries",
                "frame=best_effort_timestamp_time",
                "-of",
                "json",
                str(path.resolve()),
            ],
            timeout=90,
            stderr=subprocess.DEVNULL,
        )
        return unpaired(
            [b.get("best_effort_timestamp_time") for b in json.loads(raw)["frames"]],
            release,
            uncertainty,
        )
    if suffix != ".json":
        raise ValueError(
            "Un video aislado carece de señal directa emparejada. Usa calibración 340 o un par 162."
        )
    if path.stat().st_size > 2_000_000:
        raise ValueError("Exceso de datos")
    return compare(
        json.loads(path.read_text(), object_pairs_hook=unique), release, uncertainty
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument(
        "--retirada",
        type=float,
        required=True,
        help="Tiempo desde el primer cuadro en segundos",
    )
    parser.add_argument("--margen", type=float, default=1 / 30)
    args = parser.parse_args()
    try:
        res = inspect(args.archivo, args.retirada, args.margen)
    except (OSError, subprocess.SubprocessError, ImportError, RecursionError):
        parser.error("No se pudo verificar la toma con las dependencias locales")
    except (ValueError, KeyError, OverflowError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(res, ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
