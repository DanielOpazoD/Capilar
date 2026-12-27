"""Lecturas comparables y entradas sin etiquetas para la reconstrucción."""

import json
import sys

import numpy as np
import torch
from experto361 import MODEL
from lector364 import verify
from perfil361 import features
from politica357 import config
from politica363 import policies
from preparar355 import ready

from banco366 import OLD, B
from perfiles366 import NEWNAMES, STAGES, TAGS, cache, cache_dir, get, oldrows
from red367 import input_data


def compare(value, r, k):
    assert bool(value) == bool(r[k + "_side"]), (r["key"], k)
    if value:
        assert value["side"] == int(r[k + "_side"])
        assert (value["t"] is None) == (not r[k + "_t"])
        for f in ("t", "at"):
            if value[f] is not None:
                assert abs(value[f] - float(r[k + "_" + f])) < 1e-4


def process(tag):
    fresh = tag in NEWNAMES
    folder = B if fresh else OLD
    dest = cache_dir(tag) / f"tabla_{tag}.json"
    dest.parent.mkdir(exist_ok=True)
    if dest.exists():
        verify_cache(tag)
        return
    cache(tag)
    rr, z = get(tag)
    if tag in STAGES:
        previous = oldrows("Previo")
        quality = "historica" if tag in ("Adicional", "Regresion") else "anterior"
    else:
        if not fresh:
            previous = oldrows(tag[3:])
        quality = tag.removeprefix("old").lower()
    if not fresh:
        previous = {r["key"]: r for r in previous}
    p = folder / ("calidad_" + quality + ".json")
    ready(p)
    q = json.loads(p.read_text())
    cfg = config()
    model = json.loads(MODEL.read_text())
    ms, traces = features(z)
    inputs = {}
    for name, delta in (("std", 0), ("minus", -0.65), ("plus", 0.65)):
        x, v = input_data(z, delta)
        inputs[name + "_x"] = x
        inputs[name + "_v"] = v
    assert np.max(abs(inputs["std_x"][:, :, 0] - traces)) < 1e-4
    np.savez(cache_dir(tag) / f"inputs_{tag}.npz", **inputs)
    data = []
    for m, r in zip(ms, rr, strict=True):
        k = r["key"]
        if fresh:
            path = B / f"base/{k}.json"
            ready(path)
            src = json.loads(path.read_text())
            raw = src["base"]
            base = (
                {"t": raw["t90"], "at": raw["at"], "side": src["side"]} if raw else None
            )
        else:
            src = previous[k]
            base = (
                {
                    "t": float(src["base_t"]),
                    "at": float(src["base_at"]),
                    "side": int(src["base_side"]),
                }
                if src["base_t"]
                else None
            )
        assert src["sha"] == r["sha"]
        v = q.get(k)
        if v:
            assert v["sha"] == r["sha"]
        readings, info, _why = policies(base, m, v["x"] if v else None, model, cfg)
        keep = {
            name: readings[name] for name in ("base", "mezcla", "principal", "estricta")
        }
        if not fresh:
            for name, value in keep.items():
                compare(value, src, name)
        data.append({"key": k, "sha": r["sha"], "m": m, "p": info, "old": keep})
    temp = dest.with_suffix(".tmp")
    temp.write_text(json.dumps(data, allow_nan=False))
    temp.replace(dest)


def verify_cache(tag):
    from perfiles366 import rows

    rr = rows(tag)
    records = data(tag)
    x, v = input_cache(tag)["std"]
    assert len(rr) == len(records) == len(x) == len(v)
    for r, w, stamp in zip(rr, records, v[:, 0], strict=True):
        assert r["key"] == w["key"] and r["sha"] == w["sha"]
        assert abs(w["m"]["clock"] - stamp) < 1e-4


def data(tag):
    return json.loads((cache_dir(tag) / f"tabla_{tag}.json").read_text())


def input_cache(tag):
    with np.load(cache_dir(tag) / f"inputs_{tag}.npz", allow_pickle=False) as f:
        return {k: (f[k + "_x"], f[k + "_v"]) for k in ("std", "minus", "plus")}


if __name__ == "__main__":
    torch.set_num_threads(1)
    verify()
    for tag in sys.argv[1:] or TAGS:
        process(tag)
        print(tag, "ok", flush=True)
