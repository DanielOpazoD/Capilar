"""Preparación de la nueva cohorte independiente sin alterar las anteriores."""

import os
import runpy
import sys

from bancos75 import HERE, NEW, b

GROUP = "extra75"
NEW[GROUP] = (3320001, 80)
b.COHORTS[GROUP] = NEW[GROUP]

if __name__ in ("__main__", "__mp_main__"):
    os.environ["BANCO74"] = GROUP
    if len(sys.argv) < 2 or sys.argv[1] not in (
        "temprana",
        "referencia",
        "predecir",
        GROUP,
    ):
        import bancos75

        b.HOME = bancos75.HOME
        import cohorte74

if __name__ == "__main__":
    # Los hijos de generación usan el registro del banco al importar el módulo.
    if sys.argv[1] == "temprana":
        from concurrent.futures import ProcessPoolExecutor

        import luces75

        with ProcessPoolExecutor(int(os.getenv("WORKERS", "3"))) as pool:
            for i, _ in enumerate(
                pool.map(luces75.run, [v for v in luces75.tasks() if v[0] == GROUP]), 1
            ):
                if i % 32 == 0:
                    print(i, flush=True)
    elif sys.argv[1] in ("referencia", "predecir"):
        task = sys.argv[1]
        script = {
            "referencia": "referencia75",
            "predecir": "predecir75",
        }[task]
        sys.argv[1:] = [GROUP]
        runpy.run_path(str(HERE / (script + ".py")), run_name="__main__")
    else:
        if sys.argv[1] in ("preparar", "inferir"):
            import base74
            import lecturas74

            fn = base74.main if sys.argv[1] == "preparar" else lecturas74.main
            sys.argv[1:] = [GROUP]
            fn()
        else:
            cohorte74.main()
