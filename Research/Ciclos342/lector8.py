"""Comparador individual de investigación para la segunda prueba, sin decisión clínica."""

import argparse
from pathlib import Path

from comparar8 import check
from control8 import protect
from lector346 import analyze, display, verify


def compare(path):
    evidence = analyze(path)
    if "fecha" not in evidence:
        # Si no se pudo obtener la segunda serie, mantener el comparador original.
        from lector334r import analyze as prior

        p = prior(path)
        v = p["334"]
        baseline = {"t": v["t90"], "side": p["side"], "at": v["at"]} if v else None
        return {"334R": baseline, "Tiempo protegido": baseline, "Estricto": None}
    return {
        "334R": evidence["base"],
        "Tiempo protegido": protect(evidence["base"], evidence["fecha"]),
        "Estricto": evidence["estricto"],
    }


def show(value):
    if value is not None and value["side"] == 0:
        return "Incierto respecto de 8 s"
    return display({"estricto": value})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    args = ap.parse_args()
    if not args.video.is_file():
        ap.error("Archivo no disponible")
    check()
    verify()
    try:
        print("Laboratorio de simulación · uso experimental")
        for label, v in compare(args.video).items():
            print(label, "·", show(v))
    except ValueError as exc:
        ap.exit(2, f"Sin lectura · {exc}\n")
