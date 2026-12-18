"""Nuevas manos y misma definición, cámara y cadena de lectura que en 74."""

import os
import sys
from pathlib import Path

import banco74 as b

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r76"
NEW = {"prueba76": (3400001, 100), "replica76": (3410001, 60)}
# Cada grupo tiene dos estratos de cámara, con una separación de mil semillas.
b.COHORTS.update(NEW)
b.COHORTS["confirmacion"] = (3260001, 60)
if __name__ in ("__main__", "__mp_main__"):
    g = os.environ["BANCO74"]
    assert g in NEW
    b.HOME = HOME
    import cohorte74

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "preparar":
        import base74

        sys.argv[1:] = [g]
        base74.main()
    elif mode == "inferir":
        import lecturas74

        sys.argv[1:] = [g]
        lecturas74.main()
    else:
        cohorte74.main()
