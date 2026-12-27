"""Repetir 67 en las manos de las propuestas ambiguas. No seleccionar con estos datos."""

import shutil
from concurrent.futures import ProcessPoolExecutor

import comparar69 as ref
import numpy as np
import torch
from capas66 import save, sha

from banco71 import HERE, ROOT, fields, series
from local71 import LectorLocal71
from lotes71 import read

NAME = "mano-pulso"


def init():
    from banco63 import pool_init

    pool_init()
    ref.ROOT = ROOT
    ref.CACHE = ROOT / "anterior"
    ref.SETS[NAME] = read(ROOT / "casos-pulso.json")


def main():
    wanted = [v for v in read(ROOT / "variantes-pulso.json") if v["extra"]]
    if not wanted:
        return
    seeds = sorted(set(v["seed"] for v in wanted))
    save(ROOT / "casos-pulso.json", seeds)
    init()
    folder = ROOT / NAME
    clips = folder / "clips"
    clips.mkdir(exist_ok=True, parents=True)
    for seed in seeds:
        keep = [v for v in wanted if v["seed"] == seed]
        source = ROOT / keep[0]["group"]
        assert len(set(v["donor"] for v in keep)) == 1
        meta = read(source / f"{seed}.json")
        for r in meta:
            path = source / "clips" / (r["key"] + ".mp4")
            for v in keep:
                if r["key"] == v["original"]:
                    r.update(key=v["key"])
                    path = ROOT / "pulso" / (r["key"] + ".mp4")
                    r["sha"] = sha(path)
            shutil.copyfile(path, clips / path.name)
        save(folder / f"{seed}.json", meta)
    torch.set_num_threads(2)
    with ProcessPoolExecutor(4, initializer=init) as pool:
        ref.prior(NAME, pool, [ref.load(i) for i in range(3)])
    prev = {v["key"]: v["event"] for v in read(ROOT / (NAME + "-previo.json"))}
    actor = LectorLocal71()
    out = []
    for v in wanted:
        r = actor.analizar(clips / (v["key"] + ".mp4"), previo=prev[v["key"]])
        orig = actor.analizar(ROOT / v["group"] / "clips" / (v["original"] + ".mp4"))
        prior = next(
            p["event"] for p in read(ROOT / (v["group"] + "-previo.json")) if p["key"] == v["original"]
        )
        scene = {a["key"]: (a, h) for a, h, _, _ in series(v["group"], v["seed"])}
        donor = scene[v["donor"]][0]
        a, h = scene[v["original"]]
        t = np.arange(301) / 30.0
        d = fields(h, a, t)[3]
        u = np.maximum(0.0, t - donor["virtual"]) / donor["duration"]
        pulse = donor["flare"] * u**2 * np.exp(2 * (1 - u))
        out.append(
            dict(
                id=v["key"],
                seed=v["seed"],
                kind=v["kind"],
                priorUnaltered=prior or orig["base"],
                unaltered=prior or orig["event"],
                withPulseBefore=r["base"],
                withPulseAfter=r["event"],
                unchangedMaterialMax=1.0 - float(np.min(d)),
                apparentMax=1.0 - float(np.min(d - pulse)),
                apparentCross=float(t[np.flatnonzero(d - pulse <= 0.10)[0]]),
                newAlarm=bool(r["extra"]),
            )
        )
    save(HERE / "Ambiguos.json", out)
    print(out)


if __name__ == "__main__":
    main()
