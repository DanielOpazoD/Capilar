"""Reutilizar sin modificar los lectores históricos y sus controles de integridad."""

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos318"


def init(cache):
    import explorar168 as e
    import torch

    torch.set_num_interop_threads(1)
    torch.set_num_threads(1)
    e.CACHE = cache


def borders(cache):
    import explorar168 as e

    e.CACHE = cache
    deadline = time.monotonic() + 3600
    with ProcessPoolExecutor(3, initializer=init, initargs=(cache,)) as pool:
        while time.monotonic() < deadline:
            jobs = list(e.jobs())
            if jobs:
                assert sum(pool.map(e.test, jobs)) == len(jobs)
            elif len(list((cache / "bordes/estres").glob("*.json"))) == 768:
                return
            else:
                time.sleep(3)
    raise TimeoutError(cache)


def prepare(name, seed):
    import preparar as prep
    import previo239 as prev

    home = ROOT / "lectura" / name
    cache = home / "banco"
    cache.mkdir(parents=True, exist_ok=True)
    link = cache / "estres"
    if not link.is_symlink():
        link.symlink_to(ROOT / name, target_is_directory=True)
    assert link.resolve() == ROOT / name
    borders(cache)
    prep.W = cache
    prep.ARMS = {"estres": {"reto": range(seed, seed + 96)}}
    if name == "frontera":

        def seal(k):
            folder = cache / k
            prep.wait_for(lambda: len(list((folder / "audit").glob("*.json"))) == 96)
            rows = [
                r
                for s in prep.ARMS[k]["reto"]
                for r in prep.read(folder / "reto" / f"{s}.json")
            ]
            assert len(rows) == 768 and len({r["key"] for r in rows}) == 768
            assert all(r["T"] is None or 7.5 <= r["T"] < 8.5 for r in rows)
            assert sum(r["T"] is not None and r["T"] >= 8 for r in rows) == 192
            path = folder / "reto.json"
            prep.write(path, rows)
            prep.write(
                folder / "ready.json",
                {
                    "videos": 768,
                    "hands": 96,
                    "sha256": {"reto.json": prep.digest(path)},
                },
            )

        prep.seal = seal
    prep.one_thread()
    prep.prepare("estres")
    prev.W = home
    prev.prepare("estres")


def matrix(name):
    import preparar287 as p
    import torch

    torch.set_num_threads(1)
    p.T = ROOT / "lectura" / name
    p.TRIAL = ["Aestres"]
    p.prepare("Aestres")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    name = sys.argv[2]
    seed = {"examen": 26700001, "confirmacion": 26800001, "frontera": 26906001}[name]
    if sys.argv[1] == "perfiles":
        prepare(name, seed)
    elif sys.argv[1] == "matriz":
        matrix(name)
    else:
        raise ValueError(sys.argv)
