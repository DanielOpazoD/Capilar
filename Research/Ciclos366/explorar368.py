"""Datos de desarrollo y pruebas de discriminación. La apertura nueva requiere sello."""

import json
import sys

import torch

from banco366 import B
from etapas367 import pairs
from inferir368 import compare_arms
from intermedio368 import data, input_cache, verify_cache
from perfiles366 import NEWNAMES, TAGS, cache_dir, ready, rows


def output(tag):
    folder = B / "prueba" if tag in NEWNAMES else B
    return folder / f"salida_{tag}.json"


def render(tag):
    if tag in NEWNAMES:
        from lector370 import verify

        verify()
    ready(cache_dir(tag) / f"tabla_{tag}.json")
    verify_cache(tag)
    rr = rows(tag)
    plain = data(tag)
    inputs = input_cache(tag)
    estimates = compare_arms(inputs)
    curves = dict(
        old=inputs["std"][0][:, :, 0], **{k: v[1] for k, v in estimates.items()}
    )
    for i, (r, w) in enumerate(zip(rr, plain, strict=True)):
        assert r["key"] == w["key"] and r["sha"] == w["sha"]
        r.update(w, tag=tag)
        r.update({k: v[0][i] for k, v in estimates.items()})
        r["est"] = {k: d[i].astype(float).round(7).tolist() for k, d in curves.items()}
    if "latent" in rr[0]:
        paired = pairs(rr)
        for i, j in paired:
            rr[i]["sibling"] = rr[j]["key"]
    dest = output(tag)
    dest.parent.mkdir(exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(rr, allow_nan=False))
    tmp.replace(dest)
    return rr


def read(*tags):
    return [r for t in tags for r in json.loads(output(t).read_text())]


def split(rr):
    train = []
    adjust = []
    reg = []
    for r in rr:
        if r["tag"] in ("Regresion", "Adicional"):
            reg.append(r)
        elif r["tag"] in ("oldExamen", "oldReplica") or (
            r["tag"] == "oldEstres" and (r["seed"] - 28504001) % 50 >= 30
        ):
            adjust.append(r)
        else:
            train.append(r)
    return train, adjust, reg


if __name__ == "__main__":
    torch.set_num_threads(1)
    for tag in sys.argv[1:] or TAGS:
        if tag in NEWNAMES:
            from lector370 import verify

            verify()
        print(tag, len(render(tag)), flush=True)
