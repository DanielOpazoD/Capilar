"""Rutas y particiones de simulación sin compartir manos con 364."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
B = HERE.parents[1] / "build/ciclos366"
OLD = B.parent / "ciclos360"
SETS = {
    "examen": range(28601001, 28601021),
    "replica": range(28602001, 28602021),
    "estres": range(28604001, 28604101),
}
