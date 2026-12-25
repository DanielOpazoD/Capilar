"""Renderizar una trayectoria idéntica cambiando la rama del generador y solo su etiqueta."""

import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import banco564 as scenes
from lotes564 import HERE


def placebo(s):
    import banco69
    import factorial362
    from banco323 import g
    from regenerar439 import Recorder

    bank = scenes.bank
    base = scenes.SEEDS.start
    g.SEEDS = range(base, base + 96)
    g.setup()
    b = g.base
    meta = json.loads((bank.ROOT / f"meta/{s}.json").read_text())
    row = meta[1]
    cfg, h, _, _ = next(b.series(b.NAME, s))
    h.baseMaps = {}
    cfg.update(hand=s, exposure81=1.0, crf=18)
    n = round(cfg["start"] * 30)
    pos = b.sim.material(h, cfg)[0][0]
    key = (row["light"], row["motion"], 18)
    factorial362.LEVELS = ((row["light"],), (0, 1), (0, 18, 28))
    r = dict(
        cfg,
        arm90=scenes.scene(s)["arm"],
        goal=None,
        virtual=row["T"],
        tissue81=row["contrast"],
        family=row["family"],
        case="parada",
        mode="brusca",
        soft=0.0,
        ceiling=1 - meta[4]["limit"],
        key=meta[4]["key"],
        neighbor=row["neighbor"],
    )

    def same(hand, params, t):
        return bank.curve(
            hand,
            dict(params, goal=row["T"], case="lento", mode="completa", ceiling=0.0),
            t,
        )

    with TemporaryDirectory() as folder:
        path = Path(folder) / (meta[4]["key"] + ".mp4")
        path.touch()
        pipe = Recorder({key: path}, h.rest.shape, n, s, pos, tag="examen")
        pipe.rates = [18]
        pipe.indices = {0, 1}
        camera = b.sim.Shade(r, h)
        camera.refine = True
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            b.paint(h, r, Path(folder), camera, same)
        return dict(
            semilla=s,
            crudo=pipe.raw.hexdigest() == row["raw"],
            rgb=pipe.feed[key].hexdigest() == row["feed"],
            cuadros=pipe.index,
        )


if __name__ == "__main__":
    assert scenes.group == "bifurca"
    with ProcessPoolExecutor(2, initializer=scenes.bank.renderer) as pool:
        out = list(pool.map(placebo, scenes.SEEDS))
    print(len(out), sum(x["rgb"] for x in out))
    (HERE / "Placebo567.json").write_text(json.dumps(out, indent=2) + "\n")
