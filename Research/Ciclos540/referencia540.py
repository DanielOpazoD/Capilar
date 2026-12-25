"""Recrear geometría de la película sin enviar la geometría de examen al lector."""

from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import json, sys, subprocess
import numpy as np
from grupos544 import GROUPS, root, WORK
from banco544 import b as bank


def reference(s):
    import banco69
    from banco323 import g
    from regenerar439 import Recorder, spatial

    out = WORK / f"masks/{s}.npz"
    if out.exists():
        return s
    first = next(v.start for v in GROUPS.values() if s in v)
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    rows = json.loads((root(s) / f"meta/{s}.json").read_text())
    row = rows[1]
    cfg, h, _, _ = next(b.series(b.NAME, s))
    h.baseMaps = {}
    assert h.target == row["target"] and h.n == row["fingers"]
    n = round(cfg["start"] * 30)
    assert n == round(row["start"] * 30)
    cfg.update(hand=s, exposure81=1.0, crf=18)
    pos = b.sim.material(h, cfg)[0][0]
    key = (row["light"], row["motion"], 18)
    import factorial362

    factorial362.LEVELS = ((row["light"],), (0, 1), (0, 18, 28))
    bank.GROUPS = GROUPS
    from banco544 import design

    design.__globals__["b"].GROUPS = GROUPS
    if 31081001 <= s < 31087001:
        from banco538 import design

        bank.GROUPS = GROUPS
    if s < 31081001:
        from banco532 import design

        design.__globals__["b"].GROUPS = GROUPS
    for arm in [design(s)["arm"]]:
        r = dict(
            cfg,
            arm90=arm,
            goal=row["T"],
            virtual=row["T"],
            tissue81=row["contrast"],
            family=row["family"],
            case="lento",
            mode="completa",
            soft=0.0,
            ceiling=0.0,
            key=row["key"],
            neighbor=row["neighbor"],
        )
        with TemporaryDirectory() as folder:
            p = Path(folder) / (row["key"] + ".mp4")
            p.touch()
            pipe = Recorder(
                {key: p},
                h.rest.shape,
                n,
                s,
                pos,
                tag="replica" if first in (31079001, 31082001, 31088001) else "examen",
            )
            pipe.rates = [18]
            pipe.indices = {0, 1}
            cam = b.sim.Shade(r, h)
            cam.refine = True
            with patch.object(
                banco69,
                "subprocess",
                SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
            ):
                b.paint(h, r, Path(folder), cam, bank.curve)
            if (
                pipe.raw.hexdigest() == row["raw"]
                and pipe.feed[key].hexdigest() == row["feed"]
            ):
                steps = np.arange(9, 151, 3)
                masks = spatial(h, cam, r, pipe, n + steps, row["motion"])
                np.savez_compressed(out, masks=masks, steps=steps, sha=row["sha"])
                return s
    raise ValueError(("No reproduce RGB", s))


if __name__ == "__main__":
    (WORK / "masks").mkdir(exist_ok=True)
    with ProcessPoolExecutor(5, initializer=bank.renderer) as pool:
        for seed in pool.map(reference, [s for k in sys.argv[1:] for s in GROUPS[k]]):
            print(seed, flush=True)
