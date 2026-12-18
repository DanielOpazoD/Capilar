"""Nueva cohorte para una comprobación adicional sin añadirla al examen principal."""

import os
import runpy
import sys

from bancos76 import HERE, HOME, NEW, b

GROUP = "extra76"


def register():
    NEW[GROUP] = (3420001, 60)
    b.COHORTS[GROUP] = NEW[GROUP]


if __name__ in ("__main__", "__mp_main__"):
    register()
    os.environ["BANCO74"] = GROUP
    if len(sys.argv) < 2 or sys.argv[1] not in (
        "temprana",
        "referencia",
        "previa",
        GROUP,
    ):
        b.HOME = HOME
        import cohorte74
    if len(sys.argv) > 1 and sys.argv[1] in ("temprana", GROUP):
        import temprana76

if __name__ == "__main__":
    task = sys.argv[1]
    if task == "temprana":
        from concurrent.futures import ProcessPoolExecutor

        t = temprana76.light
        t.ROOT.mkdir(exist_ok=True)
        with ProcessPoolExecutor(int(os.getenv("WORKERS", "3"))) as pool:
            for i, _ in enumerate(
                pool.map(t.run, [v for v in t.tasks() if v[0] == GROUP]), 1
            ):
                if i % 20 == 0:
                    print(i, flush=True)
    elif task in ("referencia", "previa"):
        sys.argv[1:] = [GROUP]
        runpy.run_path(
            str(HERE / ("referencia76.py" if task == "referencia" else "archivo76.py")),
            run_name="__main__",
        )
    elif task in ("preparar", "inferir"):
        import base74
        import lecturas74

        sys.argv[1:] = [GROUP]
        (base74.main if task == "preparar" else lecturas74.main)()
    else:
        cohorte74.main()
