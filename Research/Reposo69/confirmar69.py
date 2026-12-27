"""Segundo experimento disjunto. La política principal permanece cerrada."""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

from banco63 import pool_init
from capas66 import save, sha

import banco69
from banco69 import HERE, ROOT, SETS
from decision69 import checked, decide

FRESH = {"serieA": range(2620001, 2620129), "serieB": range(2621001, 2621129)}
LOCK = HERE / "CierreB.json"


def direct(v):
    a = v["witness"]
    first = a["initial"][0]
    last = a["end"][0]
    sigma = max(0.5, a["noise"][0])
    return min(first, first - last) > 4 * sigma


def proposal(v, rule):
    event, reason = decide(v, rule)
    if event and not direct(v):
        return None, "verde débil"
    return event, reason


def signatures():
    checked()
    return {
        k: sha(HERE / k)
        for k in ("Politica.json", "Confirmacion.md", "confirmar69.py", "comparar69.py")
    }


def guard():
    assert signatures() == json.loads(LOCK.read_text())


def job(arg):
    name, seed = arg
    base = "examen" if name == "serieA" else "replica"
    with patch.object(banco69, "ROOT", ROOT / "confirmacion"):
        return banco69.work((base, seed))


def generate():
    for name, ids in FRESH.items():
        base = "examen" if name == "serieA" else "replica"
        home = ROOT / "confirmacion" / base
        (home / "clips").mkdir(exist_ok=True, parents=True)
        link = ROOT / name
        if not link.exists():
            link.symlink_to(home, target_is_directory=True)
        assert link.resolve() == home
        with ProcessPoolExecutor(int(os.getenv("NCPU", "10")), initializer=pool_init) as pool:
            for j, _ in enumerate(
                pool.map(job, [(name, i) for i in ids if not (home / f"{i}.json").exists()])
            ):
                if (j + 1) % 32 == 0:
                    print(name, j + 1, flush=True)
        records = sum([json.loads((home / f"{i}.json").read_text()) for i in ids], [])
        assert len(set(r["sha"] for r in records)) == len(records) == 6 * len(ids)
        save(ROOT / (name + ".json"), records)


if __name__ == "__main__":
    if "--cerrar" in sys.argv:
        assert not LOCK.exists()
        save(LOCK, signatures())
    guard()
    if "--generar" in sys.argv:
        generate()
    if "--leer" in sys.argv:
        import muestras69
        from banco_lectura69 import compute, load

        SETS.update(FRESH)
        sys.argv = [sys.argv[0], *FRESH]
        muestras69.main()
        models = load()
        for name in FRESH:
            compute(name, models)
