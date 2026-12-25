"""Congelar la matriz de ajuste sin abrir los nuevos lotes de examen."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
from camara558 import GROUPS
from decision561 import decide
from paneles558 import BLOCKS
from paneles558 import WORK as OLD
from secuencia560 import clip, limits

from huella565 import build
from lotes564 import HERE, TEST, WORK

USED = (
    "tracked",
    "contact",
    "zones",
    "mass",
    "bleach",
    "event",
    "blood",
    "score",
    "confirmation",
    "clock",
    "estimate",
    "forecast",
    "spreadForecast",
    "cross",
    "stall",
    "due",
    "fraction",
    "sigma",
    "ref_time",
    "fal_time",
    "red_time",
    "rg_time",
    "coherence",
    "opposite",
    "noise",
    "flow",
    "spread",
    "tail",
    "prior",
    "hit",
    "rate",
    "end",
    "d0_mean",
    "d0_sd",
    "d2_mean",
    "d2_sd",
    "d2_pos",
    "d1_relative",
    "d2_relative",
    "d2_core",
    "d2_outside",
    "d2_advance",
    "d2_decrease",
    "ref_slope",
    "ref_noise",
    "red_rise",
    "rg_rise",
    "stable556",
    "raw556",
)
LABELS = ("seed", "y", "case", "visible", "crf", "anatomy", "control", "id", "cut")


def split():
    for name, f in [
        ("inicial", HERE.parent / "Ciclos558/Examen562.npz"),
        ("adicional", HERE.parent / "Ciclos558/ExamenR562.npz"),
        ("ajuste", OLD / "ev-ajuste-8.npz"),
        ("margen", OLD / "ev-margen-8.npz"),
    ]:
        with np.load(f, allow_pickle=False) as src:
            d = dict(src)
        if "estimate" not in d:
            d.update(decide(d))
        keep = d["cut"] == 8
        e = {k: d[k][keep] for k in (*USED, *LABELS)}
        yield name, e


def gather():
    seen = set()
    for s, n in TEST.values():
        seen.update(range(s, s + n))
    for k in [GROUPS["entrena"], BLOCKS["forma"], BLOCKS["epoca"]]:
        seen.update(k)
    with ProcessPoolExecutor(3) as pool:
        for name, e in split():
            seeds = list(map(int, e["seed"][::9]))
            assert len(set(seeds)) == len(seeds) and not set(seeds) & seen
            np.testing.assert_array_equal(e["seed"], np.repeat(seeds, 9))
            seen.update(seeds)
            blocks = list(pool.map(design, seeds, chunksize=3))
            x = np.concatenate(blocks)
            np.savez(WORK / (name + ".npz"), x=x, **e)
            print(name, x.shape, (e["visible"] & (e["y"] >= 6)).sum(), flush=True)


def design(s):
    from camara558 import times

    x, _, m = build(s)
    # end se obtiene de los tiempos de las imágenes disponibles y de la retirada detectada
    dt = times(s)[0] - np.array([a["onset"] for a in m])
    return clip(x, limits(dict(dt=dt), 8))


if __name__ == "__main__":
    gather()
