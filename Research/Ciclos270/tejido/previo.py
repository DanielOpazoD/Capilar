"""Acceso a la versión de comparación. Modelos y semillas de prueba separados."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Ciclos264/continuidad"))
from escenas import scenario, pattern, D, START, AXIS, TYPES, W, H, R
from deformar import distorted
from reciente import Recent

__all__ = [
    "scenario",
    "pattern",
    "D",
    "START",
    "AXIS",
    "TYPES",
    "W",
    "H",
    "R",
    "distorted",
    "Recent",
]
