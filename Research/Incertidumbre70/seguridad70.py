"""Segundo conjunto de desarrollo sin contacto con los exámenes. No cambia pesos ni bandas."""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import inferir69
from banco63 import pool_init
from capas66 import save

import banco70 as sim
import extraer70
import inferir70
import lotes70

NAME = "seguro"
IDS = range(2710001, 2710193)


def render(seed):
    with patch.object(sim, "series", lambda name, i: series("replica" if i > 2710096 else "examen", i)):
        return sim.work((NAME, seed))


series = sim.series


def run():
    sim.SETS[NAME] = IDS
    path = sim.ROOT / NAME
    if "--leer" in sys.argv:
        sys.argv = sys.argv[:1] + [NAME]
        extraer70.main()
        lotes70.run(NAME, inferir70.load(), inferir69.load())
    else:
        (path / "clips").mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(int(os.environ.get("NCPU", "10")), initializer=pool_init) as pool:
            for j, k in enumerate(
                pool.map(render, [i for i in IDS if not (path / f"{i}.json").exists()])
            ):
                if j % 24 == 23:
                    print(j + 1, flush=True)
        meta = sum([json.loads((path / f"{i}.json").read_text()) for i in IDS], [])
        assert len({r["sha"] for r in meta}) == len(meta) == 6 * len(IDS)
        save(path.with_suffix(".json"), meta)


if __name__ == "__main__":
    run()
