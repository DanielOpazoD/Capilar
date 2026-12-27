"""Bancos cerrados de 200 y 200 manos. Reutilizar el generador y el lector de 76."""

import json
import os
import runpy
import sys
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

BANKS = {"ciega78": (3600001, 100), "replica78": (3610001, 100)}
GROUP = (
    os.environ.get("BANCO74", "ciega78")
    if __name__ in ("__main__", "__mp_main__")
    else "ciega78"
)
SEEDS = BANKS[GROUP]
HOME = Path(__file__).resolve().parents[2] / "build" / "r78"


@contextmanager
def registrar(group="ciega78"):
    """Leer *solo* el banco indicado en este contexto, sin alterar las rutas al salir."""
    import archivo76 as a
    import predecir76 as p

    with (
        patch.object(a, "NEW", {group: BANKS[group]}),
        patch.object(a, "GROUPS", (group,)),
        patch.object(a, "HOME", HOME),
        patch.object(a, "CACHE", HOME / "antes"),
        patch.object(p, "GROUPS", (group,)),
        patch.object(p, "DEST", HOME / "salidas"),
    ):
        yield group


def sellar():
    """Comprobar la partición y huellas sin puntuar ni imprimir predicciones."""
    from capas66 import save, sha

    if not __debug__:
        raise RuntimeError("La verificación requiere las aserciones de Python.")

    start, size = SEEDS
    path = HOME / GROUP
    seeds = set()
    clips = set()
    for index, name in enumerate(("examen", "replica")):
        folder = path / name
        table = json.loads((path / f"{name}.json").read_text())
        lo = start + index * 1000
        assert Counter(r["seed"] for r in table) == {k: 6 for k in range(lo, lo + size)}
        for r in table:
            movie = folder / "clips" / (r["key"] + ".mp4")
            assert r["sha"] == sha(movie)
            clips.add(r["sha"])
            seeds.add(r["seed"])
    assert len(clips) == 12 * size and len(seeds) == 2 * size
    # Cada archivo por semilla corresponde a una mano completa en este generador.
    for number in (74, 75, 76, 77):
        base = HOME.parent / f"r{number}"
        for pattern in (
            "*/examen/*.json",
            "*/replica/*.json",
            "entrena/*.json",
            "verifica/*.json",
        ):
            for item in base.glob(pattern):
                if item.stem.isdecimal():
                    assert int(item.stem) not in seeds
    assert len(list((path / "reto").glob("*.json"))) == 32 * (size // 5)
    for k, (a, n) in BANKS.items():
        if k != GROUP:
            assert seeds.isdisjoint(range(a, a + n))
            assert seeds.isdisjoint(range(a + 1000, a + 1000 + n))
    for seed in seeds:
        for mode in ("pulso", "cromatica"):
            assert (HOME / "temprana" / f"{seed}-{mode}.json").is_file()
    files = [
        f"{folder}/{GROUP}.{ext}"
        for folder, ext in (
            ("referencia", "json"),
            ("referencia", "npy"),
            ("antes", "json"),
            ("salidas", "json"),
        )
    ]
    save(
        path / "sello.json",
        {
            "hands": len(seeds),
            "films": len(clips),
            "movies_sha256": sha256("".join(sorted(clips)).encode()).hexdigest(),
            "sha256": {k: sha(HOME / k) for k in files},
        },
    )


def lanzar(task):
    if task == "sellar":
        sellar()
        return
    import bancos76 as cfg

    cfg.HOME = HOME
    cfg.NEW[GROUP] = cfg.b.COHORTS[GROUP] = SEEDS
    os.environ["BANCO74"] = GROUP
    if task == "predecir":
        if __name__ == "__main__":
            from predecir76 import main

            main([GROUP])
        return
    if task not in ("temprana", "referencia", "previa", GROUP):
        cfg.b.HOME = HOME
        import cohorte74
    if task in ("temprana", GROUP):
        import temprana76
    if __name__ != "__main__":
        return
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
            str(
                cfg.HERE
                / ("referencia76.py" if task == "referencia" else "archivo76.py")
            ),
            run_name="__main__",
        )
    elif task in ("preparar", "inferir"):
        import base74
        import lecturas74

        sys.argv[1:] = [GROUP]
        (base74.main if task == "preparar" else lecturas74.main)()
    else:
        cohorte74.main()


if __name__ in ("__main__", "__mp_main__"):
    lanzar(sys.argv[1] if len(sys.argv) > 1 else "")
