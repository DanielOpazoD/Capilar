"""Recuperar trayectorias históricas para todas las entradas nuevas, incluidas las débiles."""

import os
from concurrent.futures import ProcessPoolExecutor

import banco71
import historico71 as h
import lotes72
import numpy as np
import torch
from banco63 import pool_init
from inferir73 import load
from paquete71 import sensors
from preparar73 import BANKS
from seleccion73 import records

from base74 import cache, path, quality, raw, read, summarize


def historical(name, nets, pool):
    dest = path("historico", name)
    if dest.exists():
        return
    rows = []
    tag = name[3:]
    many = tag.startswith("prev-")
    keys = []
    items = {}
    if many:
        earlier = tag[5:]
        home, obs, seeds = h.source(earlier)
        with np.load(h.cache(earlier), allow_pickle=False) as f:
            stored = dict(zip(f["keys"], f["x"], strict=True))
        jobs = {}
        by = {}
        for seed in seeds:
            for j, d in enumerate(read(obs / f"{seed}.json")):
                by[d["key"]] = (seed, j, d.get("origin"))
    for j, (r, p) in enumerate(
        zip(records("historico", name), lotes72.original(name), strict=True)
    ):
        key = r["key"]
        assert p["key"] == key
        a = summarize(r, p)
        rows.append(a)
        if not quality(a["base"], a["q"]):
            continue
        keys.append(key)
        if not many:
            items[key] = raw(banco71.ROOT, tag, r["seed"], j % 6)
        elif key in stored:
            items[key] = stored[key]
        else:
            seed, _, origin = by[key]
            assert origin is not None
            jobs[key] = (home / "clips" / (key + ".mp4"), r["sha"], origin)
    if many:
        print(name, "relecturas", len(jobs), flush=True)
        for k, native in zip(jobs, pool.map(h.compute, jobs.values()), strict=True):
            seed, j, _ = by[k]
            with np.load(obs / f"{seed}.npz", allow_pickle=False) as f:
                items[k] = sensors(native, f["clean"][j, 0], f["vis"][j, 0])
    cache(dest, rows, keys, [items[k] for k in keys], nets)


if __name__ == "__main__":
    torch.set_num_threads(2)
    nets = load()
    with ProcessPoolExecutor(
        int(os.getenv("WORKERS", "3")), initializer=pool_init
    ) as pool:
        for name in BANKS["historico"][1]:
            historical(name, nets, pool)
