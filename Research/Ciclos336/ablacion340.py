"""Diagnóstico posterior. Repetir Hill 1× sin la rampa de color conservando todo lo demás."""

import csv
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import patch

from evaluar340 import read
from simulador338 import SEEDS, B, Branches, design, fields, setup

SAVE = B / "sinRampa"


def pair(seed):
    import banco69
    from banco323 import g

    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    _, T, arm, limit = design(seed)
    cfg.update(arm90=arm, exposure81=1.0, hand=seed)
    p = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    rows = json.loads((B / f"meta/{seed}.json").read_text())
    for m in rows:
        if m["family"] != "hill" or m["contrast"] != 1 or m["camera"] != "perfil":
            continue
        stop = m["T"] is None
        r = dict(
            cfg,
            goal=m["T"],
            virtual=T,
            tissue81=1.0,
            family="hill",
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=limit if stop else 0.0,
            key=m["key"],
        )
        files = {
            k: SAVE / (prefix + m["key"] + ".mp4")
            for k, prefix in [("perfil", "check"), ("movimiento", "")]
        }
        cam = b.sim.Shade(r, h)
        cam.refine = True
        branch = Branches(files, h.rest.shape, n, seed, p)
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=branch.spawn),
        ):
            b.paint(h, r, SAVE, cam, fields)
        assert (
            branch.raw.hexdigest() == m["raw"]
            and branch.feed["perfil"].hexdigest() == m["feed"]
        )
        assert sha256(files["perfil"].read_bytes()).hexdigest() == m["sha"]
    return seed


def init():
    from extraer314 import init as initialize

    initialize()


def run(m):
    from lector334r import analyze

    key = m["key"]
    path = SAVE / (key + ".mp4")
    if sha256((SAVE / ("check" + key + ".mp4")).read_bytes()).hexdigest() != m["sha"]:
        raise ValueError("El gemelo no coincide")
    pred = analyze(path)
    event = pred["334"] or {}
    return {
        "key": key,
        "sha": sha256(path.read_bytes()).hexdigest(),
        "t90": event.get("t90"),
        "at": event.get("at"),
        "side": pred["side"],
        "route": pred["route"],
    }


def main():
    if not __debug__:
        raise ValueError("Habilitar aserciones")
    if sys.argv[1] == "crear":
        SAVE.mkdir(exist_ok=True)
        with ProcessPoolExecutor(6, initializer=setup) as pool:
            for i, _ in enumerate(pool.map(pair, SEEDS), 1):
                if i % 10 == 0:
                    print(i, flush=True)
    elif sys.argv[1] == "leer":
        from base339 import verify

        verify()
        items = [
            {"key": r["key"], "sha": r["sha"]}
            for r in read("Tomas340.csv")
            if r["family"] == "hill"
            and r["contrast"] == "1.0"
            and r["camera"] == "perfil"
        ]
        assert len(items) == 100
        with ProcessPoolExecutor(6, initializer=init) as pool:
            data = []
            for i, r in enumerate(pool.map(run, items), 1):
                data.append(r)
                if i % 10 == 0:
                    print(i, flush=True)
        verify()
        with (B / "Ablacion340.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    else:
        raise ValueError(sys.argv)


if __name__ == "__main__":
    main()
