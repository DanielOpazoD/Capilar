"""Reutilizar sin alterar los extractores históricos en procesos aislados."""

import importlib
import sys
from rutas520 import WORK


def mount(name):
    import banco520

    if not __debug__ or banco520.ROOT != WORK / "banco":
        raise RuntimeError("Banco incorrecto")
    # Los procesos secundarios de multiprocesamiento deben resolver la misma caché.
    sys.modules["banco490"] = banco520
    stage = importlib.import_module(name)
    stage.WORK = WORK
    if name == "mapas490":
        stage.LOCAL = WORK / "local486"
    return stage


def execute(name, stage, args):
    if name == "mapas490":
        stage.run(args[0], "490", args[1:])
    elif name in ("contacto490", "trayectoria490"):
        stage.run(490, args)
    elif name == "optica490":
        for tag in args:
            stage.extract(tag)
    elif name in ("preparar490", "historico490"):
        from evaluar442 import worker_init
        from lector490 import verify

        worker_init()
        if name == "preparar490":
            verify()
        for tag in args:
            stage.prepare(tag)
            if name == "historico490":
                stage.finish(tag)
    elif name == "historico486":
        for tag in args:
            stage.prepare(tag)
            stage.infer(tag)
    elif name == "observar490":
        for tag in args[1:]:
            if args[0] == "zonas":
                stage.wait(WORK / f"trayectoria490{tag}.json")
                stage.prepare(tag)
            elif args[0] == "unir":
                stage.wait(WORK / f"local{tag}.json")
                stage.wait(WORK / f"features{tag}.json")
                stage.combine(tag)
            else:
                raise ValueError(args[0])
    else:
        raise ValueError(name)


if __name__ in ("__main__", "__mp_main__"):
    name = sys.argv[1]
    if name not in (
        "mapas490",
        "contacto490",
        "trayectoria490",
        "optica490",
        "preparar490",
        "historico490",
        "historico486",
        "observar490",
    ):
        raise ValueError(name)
    stage = mount(name)
    if __name__ == "__main__":
        execute(name, stage, sys.argv[2:])
