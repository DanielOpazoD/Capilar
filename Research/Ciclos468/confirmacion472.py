"""Último grupo independiente. Conserva intactas todas las decisiones y tiempos 472R."""

import sys
from extension472 import banco472

TAG = "confirmacion"
banco472.GROUPS[TAG] = range(31031001, 31031025)

if __name__ == "__main__":
    if sys.argv[1] == "medir":
        from evaluar442 import worker_init
        from preparar472 import prepare

        worker_init()
        prepare(TAG)
    elif sys.argv[1] == "registro":
        from mapas468 import run

        for mode in ("cache", "map"):
            run(mode, "472", [TAG])
    elif sys.argv[1] == "optica":
        from optica472 import extract

        extract(TAG)
    else:
        sys.argv[2:] = [TAG]
        banco472.main()
