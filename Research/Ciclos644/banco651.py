"""Dos réplicas de selección y dos de confirmación para el análisis de 651–652.

Desde Ciclos644 con entorno.sh cargado, usar "$P" -Bu banco651.py para las
cuatro réplicas. Las fases datos, check y cache se pueden ejecutar por separado.
Para MPS se definen CAPILAR_610, CAPILAR_616, CAPILAR_624, CAPILAR_631 y
CAPILAR_638 como mps. Los archivos se guardan en build/ciclos644.

Importar banco651 registra las réplicas en este proceso. Tras ello se puede
usar banco644.rows("e651base"), banco644.cached("f651tono") para a, f, g, h
y banco644.blocks("g652deriva", size=192) para z, q, pos sin etiquetas.
Iterar banco651.EXAM y banco651.CONFIRM por separado. El registro respeta
los diccionarios originales de selección y de confirmación de banco644.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor

import banco644 as bank

# Los inicios redondos se solapaban con Ciclos210/banco/generar.py y
# Ciclos210/frontera/frontera210.py. El desplazamiento conserva el balance.
EXAM = {"e651": (11_350_000, 2048), "f651": (11_450_000, 2048)}
CONFIRM = {"g652": (11_550_000, 2048), "h652": (11_650_000, 2048)}
EXTRA = {**EXAM, **CONFIRM}
WORK = bank.WORK
CAMERAS = bank.CAMERAS


def register():
    bank.register()
    known = dict(bank.raw.SPLITS)
    for name, (start, n) in EXTRA.items():
        for split, (seed, count) in known.items():
            if name == split:
                if (start, n) != (seed, count):
                    raise ValueError("Identificador reutilizado")
            elif max(start, seed) < min(start + n, seed + count):
                raise ValueError(f"Familias compartidas por {name} y {split}")
        known[name] = start, n
    bank.SPLITS.update(EXTRA)
    bank.PLAN.update(
        {
            s + light: (start, n, "mixto")
            for s, (start, n) in EXTRA.items()
            for light in CAMERAS
        }
    )
    bank.register()


register()


def prepare(partitions, stage="todo", workers=6):
    names = list(partitions)
    if not names or len(set(names)) != len(names) or set(names) - EXTRA.keys():
        raise ValueError("Se requieren particiones nuevas y sin repetir")
    if workers < 1 or stage not in {"todo", "datos", "check", "cache"}:
        raise ValueError("Configuración no válida")
    register()
    for split in names:
        if stage in ("todo", "datos"):
            bank.raw.generate(split, work=WORK, workers=8)
        bank.raw.verify(split, work=WORK)
    if stage in ("todo", "cache"):
        banks = [name + light for name in names for light in CAMERAS]
        with ProcessPoolExecutor(
            min(workers, len(banks)), initializer=register
        ) as pool:
            list(pool.map(bank._reference, banks))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("partitions", choices=list(EXTRA), nargs="*")
    cli.add_argument(
        "--fase", choices=("todo", "datos", "check", "cache"), default="todo"
    )
    cli.add_argument("--workers", type=int, default=6)
    args = cli.parse_args()
    prepare(args.partitions or EXTRA, args.fase, args.workers)
