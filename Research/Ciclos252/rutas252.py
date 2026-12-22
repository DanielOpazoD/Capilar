from pathlib import Path
from rutas246 import (
    T as LAST,
    LAST as EARLIER,
    ROOT as PRIOR,
    DEV,
    BUILD,
    read,
    write,
    A,
)

ROOT = Path(__file__).resolve().parent
T = BUILD / "ciclos252"
