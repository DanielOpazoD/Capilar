"""Visor autónomo de la separación de contraste en tejido, entorno y procesador."""

import argparse
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos623"
DEST = HERE / "Capilar627-Optica.html"
CHANNELS = ("tejido", "entorno", "procesador")
CAMERAS = ("normal", "adaptada")


def _number(x):
    return type(x) in (float, int) and math.isfinite(x)


def _validate(examples, metrics):
    if not examples or not metrics["pares"] or not metrics["familias"]:
        raise ValueError("Sin ejemplos o métricas")
    for scene in examples:
        if not scene["id"] or not scene["caso"]:
            raise ValueError("Faltan identificadores")
        for camera in CAMERAS:
            view = scene[camera]
            signal = view["observado"]
            if len(signal) != 101 or not all(map(_number, signal)):
                raise ValueError("Se requieren 101 observaciones por toma")
            for field in ("objetivo", "modelo"):
                data = view[field]
                if len(data) != 101 or not all(
                    len(row) == 3 and all(map(_number, row)) for row in data
                ):
                    raise ValueError(f"Señal {field} inválida")
            for y, row in zip(signal, view["objetivo"], strict=True):
                if not math.isclose(y, sum(row), abs_tol=1e-6):
                    raise ValueError("La suma simulada no reproduce la observación")
        for a, b in zip(
            scene["normal"]["objetivo"], scene["adaptada"]["objetivo"], strict=True
        ):
            if a[:2] != b[:2] or a[2] != 0:
                raise ValueError("La adaptación debe modificar solo el procesador")
    for method in ("modelo", "trivial"):
        for camera in CAMERAS:
            summary = metrics[method][camera]["mae"]
            if any(not _number(summary[k]) or summary[k] < 0 for k in CHANNELS):
                raise ValueError("Error medio inválido")
        delta = metrics[method]["cambio"]["maeCambio"]
        if any(not _number(delta[k]) or delta[k] < 0 for k in CHANNELS):
            raise ValueError("Error de cambio inválido")


def render(work=WORK, dest=DEST):
    data = json.loads((Path(work) / "Optica627.json").read_bytes())
    examples, metrics = data["ejemplos"], data["metricas"]
    extra = Path(work) / "Ejemplo628.json"
    if extra.is_file():
        examples.insert(0, json.loads(extra.read_bytes()))
    _validate(examples, metrics)
    source = (HERE / "panelOptico627.html.in").read_text()
    marker = "/*DATOS627*/"
    if source.count(marker) != 1:
        raise ValueError("Marcador del visor incorrecto")
    payload = json.dumps(
        {"ejemplos": examples, "metricas": metrics},
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    Path(dest).write_text(source.replace(marker, payload.replace("<", r"\u003c")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument("--salida", type=Path, default=DEST)
    args = cli.parse_args()
    render(args.directorio, args.salida)
