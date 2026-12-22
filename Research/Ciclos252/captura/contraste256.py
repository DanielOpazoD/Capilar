#!/usr/bin/env python3
"""Análisis exploratorio de cambios lentos en JSON 256 local, sin escribir archivos."""
import sys
sys.dont_write_bytecode = True

import argparse
import gzip
import json
from pathlib import Path
from statistics import mean

from auditar256 import HERE, calculate, contrast, require, verify


def slow(report, ref):
    groups = {}
    previous = None
    section = 0
    for a, b in zip(report["direct"], report["decoded"]):
        u, v = (contrast(frame, ref, report["pixelsPerRegion"]) for frame in (a, b))
        t = a["us"], b["us"]
        require(abs(t[0] - t[1]) <= 4000 and min(t) >= 0, "Desfase")
        if previous is not None:
            dt = [x-y for x, y in zip(t, previous)]
            require(min(dt) > 0, "Orden")
            if max(dt) > 50000:
                section += 1
        previous = t
        if u is None or v is None:
            section += 1
            continue
        groups.setdefault((section, t[0] // 250000), []).append((u, v))

    changes = []
    for (section, index), source in groups.items():
        target = groups.get((section, index + 4), [])
        if min(len(source), len(target)) >= 6:
            changes.append(tuple(mean(y[k] for y in target) - mean(x[k] for x in source)
                                 for k in range(2)))
    if not changes:
        return dict(windows=0)
    error = mean(abs(x - y) for x, y in changes)
    return dict(windows=len(changes), meanAbsoluteError=error,
                meanAbsoluteDirect=mean(abs(x) for x, y in changes),
                meanAbsoluteDecoded=mean(abs(y) for x, y in changes))


def analyze(report):
    require(report["version"] == 256, "Versión")
    require((report["width"], report["height"], report["pixelsPerRegion"]) == (1080, 1920, 1521),
            "Geometría")
    require(2 <= len(report["direct"]) == len(report["decoded"]) <= 1200, "Parejas")
    require(all(len(f["colors"]) == 7 for f in report["direct"] + report["decoded"]), "Regiones")
    out = {name: report[name] for name in ("cameraDrops", "gaps", "unlocked", "redWarnings")}
    for ref, label in ((5, "near"), (6, "far")):
        stats = calculate(report, label)
        verify(stats, report[label], label)
        out[label] = dict(fast=stats, slow=slow(report, ref))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", nargs="?", type=Path, help="JSON 256 local o banco sintético si se omite")
    args = parser.parse_args()
    if args.archivo:
        require(args.archivo.stat().st_size < 8000000, "Archivo demasiado grande")
        out = analyze(json.loads(args.archivo.read_bytes()))
    else:
        bank = json.loads(gzip.decompress((HERE / "Ensayos.json.gz").read_bytes()))
        out = {name: analyze(report)["far"]["slow"] for name, report in bank.items()}
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
