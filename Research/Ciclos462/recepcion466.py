"""Serie externa. Fijar predicciones antes de leer las referencias. Solo archivos locales."""

import argparse
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import statistics


def freeze(folder, dest, analyze=None):
    if analyze is None:
        from lector466 import analyze
    clips = sorted(
        p
        for p in folder.iterdir()
        if p.is_file()
        and p.suffix.lower() in {".mp4", ".mov", ".m4v"}
        and not p.is_symlink()
    )
    if not clips:
        raise ValueError("Sin películas disponibles")
    records = {}
    for p in clips:
        key = sha256(p.read_bytes()).hexdigest()
        if key in records:
            raise ValueError("Película duplicada")
        try:
            r = analyze(p)
            records[key] = {
                "466": r["T90"],
                "460": r.get("prior460"),
                "460R": r.get("revision460"),
                "448": r.get("previous"),
                "454": r.get("prior454"),
                "motivo": r["reason"],
            }
        except (
            ValueError,
            RuntimeError,
            IndexError,
            OSError,
            KeyError,
            TypeError,
        ) as err:
            records[key] = dict.fromkeys(("448", "454", "460", "460R", "466"))
            records[key]["motivo"] = "fallo de lectura " + type(err).__name__
    with dest.open("x") as f:
        json.dump(records, f, allow_nan=False, indent=2)
    return len(records)


def compare(predictions, annotations):
    with annotations.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    clips = json.loads(predictions.read_text())
    keys = [r["sha256"] for r in rows]
    if not clips or len(keys) != len(set(keys)) or set(keys) != set(clips):
        raise ValueError("Faltan tomas o hay duplicados")
    report = {}
    for r in rows:
        kind = r["referencia"]
        if kind not in ("T90", "T95", "visual", "sin_cruce_T90", "sin_referencia") or r[
            "seleccion"
        ] not in ("incluida", "descartada", "desconocida"):
            raise ValueError("Revisar tipo de referencia y selección")
        val = float(r["segundos"]) if r["segundos"] else None
        if (kind in ("T90", "T95", "visual")) != (val is not None) or (
            val is not None and (not math.isfinite(val) or val <= 0)
        ):
            raise ValueError("Revisar duración")
        for code in ["448", "454", "460", "460R", "466"]:
            a = clips[r["sha256"]][code]
            g = report.setdefault(
                (kind, r["seleccion"], code),
                dict(
                    n=0, salidas=0, fallosTecnicos=0, pares=[], fp=0, lado=0, aciertos=0
                ),
            )
            g["n"] += 1
            g["fallosTecnicos"] += int(
                clips[r["sha256"]]["motivo"].startswith("fallo de lectura")
            )
            if not a:
                continue
            g["salidas"] += 1
            if kind == "sin_cruce_T90":
                g["fp"] += 1
            if kind == "T90":
                g["lado"] += int((val >= 8) != (a["side"] == 1))
            if val is not None and a["side"] == -1 and (kind != "T90" or val < 8):
                e = abs(val - a["t"])
                g["pares"].append(e)
                if kind == "T90":
                    g["aciertos"] += int(e < 0.5 - 1e-9)
    out = []
    for (kind, status, code), g in sorted(report.items()):
        errors = g.pop("pares")
        for k in ("lado", "aciertos", "fp"):
            if kind != ("sin_cruce_T90" if k == "fp" else "T90"):
                del g[k]
        out.append(
            dict(
                referencia=kind,
                seleccion=status,
                lector=code,
                pares=len(errors),
                diferenciaAbsolutaMedia=statistics.mean(errors) if errors else None,
                **g,
            )
        )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("predicciones", type=Path)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--carpeta", type=Path)
    group.add_argument("--referencias", type=Path)
    args = p.parse_args()
    if args.carpeta:
        print(freeze(args.carpeta, args.predicciones))
    else:
        print(
            json.dumps(
                compare(args.predicciones, args.referencias), indent=2, allow_nan=False
            )
        )
