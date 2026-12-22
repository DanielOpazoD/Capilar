from pathlib import Path
from rutas258 import (
    T as LAST,
    ROOT as PRIOR,
    DEV,
    BUILD,
    read,
    write,
    A,
)

ROOT = Path(__file__).resolve().parent
T = BUILD / "ciclos264"

__all__ = ["LAST", "PRIOR", "A", "ROOT", "DEV", "BUILD", "T", "read", "write"]
