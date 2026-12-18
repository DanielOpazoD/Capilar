"""Banco adicional de 120 manos generado al encontrar un falso de iluminación temprana."""

import os
import sys

import banco74 as b

GROUP = "confirmacion"
b.COHORTS[GROUP] = (3260001, 60)

if __name__ in ("__main__", "__mp_main__"):
    os.environ["BANCO74"] = GROUP
    import cohorte74

if __name__ == "__main__":
    if sys.argv[1] == "preparar":
        import base74

        sys.argv[1:] = [GROUP]
        base74.main()
    elif sys.argv[1] == "inferir":
        import lecturas74

        sys.argv[1:] = [GROUP]
        lecturas74.main()
    else:
        cohorte74.main()
