"""Perfiles ciegos vía la misma ruta por lotes validada en 318."""

import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DEST = Path(__file__).resolve().parents[2] / "build/ciclos324/codec"
CACHE = DEST / "preparacion" / "banco"
FIRST = 27300001


def initialize():
    import explorar168 as e
    import torch

    torch.set_num_interop_threads(1)
    torch.set_num_threads(1)
    e.CACHE = CACHE


def border():
    import explorar168 as e

    e.CACHE = CACHE
    deadline = time.monotonic() + 3600
    with ProcessPoolExecutor(1, initializer=initialize) as pool:
        while time.monotonic() < deadline:
            jobs = list(e.jobs())
            if jobs:
                assert sum(pool.map(e.test, jobs)) == len(jobs)
            elif (
                len(list((CACHE / "bordes/estres").glob("*.json"))) == 768
                and (DEST / "reto.json").is_file()
            ):
                return
            else:
                time.sleep(2)
    raise TimeoutError(CACHE)


def prepare():
    import preparar as prep
    import previo239 as prev

    CACHE.mkdir(exist_ok=True, parents=True)
    link = CACHE / "estres"
    link.mkdir(exist_ok=True)
    for name in ("raw", "reto"):
        if not (link / name).is_symlink():
            (link / name).symlink_to(DEST / name, target_is_directory=True)
        assert (link / name).resolve() == DEST / name
    border()
    rows = json.loads((DEST / "reto.json").read_text())
    assert len(rows) == 768 and len({r["key"] for r in rows}) == 768
    assert len(list((link / "raw").glob("*.npz"))) == 768
    # El adaptador histórico requiere "mode". No introducir el desenlace en ese campo.
    for seed in range(FIRST, FIRST + 96):
        group = [r for r in rows if r["seed"] == seed]
        assert len(group) == 8
        dst = link / "reto" / f"{seed}.json"
        data = json.loads(dst.read_text())
        assert all(
            {k: v for k, v in r.items() if k != "mode"} == t
            for r, t in zip(data, group, strict=True)
        )
        if not all(r.get("mode") == "captura" for r in data):
            dst.write_text(
                json.dumps([dict(r, mode="captura") for r in data], allow_nan=False)
            )
    prep.W = CACHE
    prep.ARMS = {"estres": {"reto": range(FIRST, FIRST + 96)}}
    prep.write(link / "reto.json", rows)
    prep.write(
        link / "ready.json",
        {
            "videos": 768,
            "hands": 96,
            "sha256": {"reto.json": prep.digest(link / "reto.json")},
        },
    )

    def verify(k):
        assert k == "estres" and prep.read(link / "ready.json")["sha256"][
            "reto.json"
        ] == prep.digest(link / "reto.json")

    prep.seal = verify
    prep.one_thread()
    prep.prepare("estres")
    prev.W = CACHE.parent
    prev.prepare("estres")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    prepare()
