"""Registra y empaqueta los 150 puntos con la ruta histórica idéntica."""

from reticula282 import T, TRIAL, EXTRA
from preparar263 import (
    inputs,
    standard,
    assemble,
    profile,
    previous,
    summary,
    obs,
    batch,
    state,
    write,
)
from sello280 import verify
import numpy as np


def prepare(name):
    if name not in TRIAL + [EXTRA]:
        raise ValueError(name)
    verify()
    for d in ["entradas", "raw"]:
        (T / d).mkdir(exist_ok=True)
    path = T / "entradas" / (name + ".npz")
    if path.exists():
        raise FileExistsError(path)
    k = name[1:]
    home = T / "confirmacion" if name == EXTRA else T
    m, keys, rows, x, geom, start = standard(k, home)
    ids = {key: i for i, key in enumerate(keys)}
    assert len(ids) == len(keys)
    for r in m:
        r["index"] = ids.get(r["key"])
    a = dict(**inputs(rows), x=x, geom=geom, start=start)
    raw = np.concatenate(
        list(
            assemble(
                [home / "banco" / k / "raw" / (key + ".npz") for key in keys], x, start
            )
        )
    ).astype("e")
    np.save(T / "raw" / (name + ".npy"), raw)
    v = profile(raw, a["base"])
    p = previous(a)
    pred = batch(a, v, p)
    for r in m:
        r["244"] = pred[r["index"]]["244"] if r["index"] is not None else None
    fields, aux = obs(raw)
    a.update(
        pred244=np.array([bool(r["244"]) for r in pred]),
        date244=np.array(
            [r["244"]["t90"] if r["244"] else a["base"][i] for i, r in enumerate(pred)]
        ),
        q238=p["tests"],
        green=v["margin"],
        quality=v["available"],
        fields=fields,
        aux=aux,
        risks244=np.array([r["riesgos"] for r in pred]),
    )
    data = state(a, summary(raw))
    records = [
        {
            k: r[k]
            for k in (
                "key",
                "seed",
                "bank",
                "slot",
                "contrast",
                "T",
                "start",
                "index",
                "244",
            )
        }
        for r in m
    ]
    verify()
    write(path.with_suffix(".json"), records)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, **data)
    tmp.replace(path)
    print(name, len(m), len(keys), flush=True)


if __name__ == "__main__":
    import sys, torch

    torch.set_num_threads(1)
    for arg in sys.argv[1:]:
        for k in TRIAL + [EXTRA] if arg == "nuevo" else [arg]:
            prepare(k)
