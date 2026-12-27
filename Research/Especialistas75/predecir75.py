"""La inferencia solo consume observaciones medidas en la pantalla de cada película."""

import os
import sys
import time

import torch
from capas66 import save, sha

from bancos75 import HERE, HOME  # isort: skip
from base74 import DEV, read

from inferir75 import load
from perfiles75 import signatures
from referencia75 import CACHE, get

DEST = HOME / "perfiles"


def source(group):
    return dict(
        weights=sha(HERE / "Entrenamiento.json"),
        model=sha(HERE / "inferir75.py"),
        profiles=sha(HERE / "perfiles75.py"),
        kinetic=[
            sha(HERE / name)
            for name in ("cinetica75.py", "cinetica.npz", "prefijo75.py")
        ],
        reference=sha(CACHE / f"{group}.json"),
    )


def cached(group):
    y = read(DEST / f"{group}.json")
    assert y["source"] == source(group)
    rows, a = get(group)
    assert len(y["predictions"]) == len(a)
    for r in rows:
        r["d"] = y["predictions"][r["index"]] if "index" in r else None
    return rows


def main(groups):
    if any(g not in DEV for g in groups):
        from politica75 import verify

        verify()
    torch.set_num_threads(2)
    DEST.mkdir(exist_ok=True)
    device = os.getenv(
        "DEVICE75", "mps" if torch.backends.mps.is_available() else "cpu"
    )
    nets = [m.to(device) for m in load()]
    for g in groups:
        target = DEST / f"{g}.json"
        if not target.exists():
            t0 = time.monotonic()
            _, xs = get(g)
            results = signatures(nets, xs)
            save(target, dict(source=source(g), predictions=results))
            print(g, len(results), round(time.monotonic() - t0, 2), flush=True)
        cached(g)


if __name__ == "__main__":
    main(sys.argv[1:] or DEV)
