"""Reproduce las entradas de 244 y 250 sin escribir sobre los bancos anteriores."""

import numpy as np
from rutas252 import T, LAST, read, write
from preparar251 import (
    ARCHIVE as OLD,
    TRIAL as PAST,
    standard,
    inputs,
    assemble,
    profile,
    previous,
    obs,
    batch,
)
from contraste248 import summary
from estado import state
from sello250 import verify

ARCHIVE = OLD + PAST + ["Zestres"]
TRIAL = ["Y173", "Yderiva", "Yestres"]
EXTRA = "Vestres"


def fresh(k, home=T, label=None):
    m, keys, rows, x, geom, start = standard(k, home)
    ids = {key: i for i, key in enumerate(keys)}
    assert len(keys) == len(ids)
    for r in m:
        i = ids.get(r["key"])
        r["index"] = i
        r["232"] = rows[i]["232"] if i is not None else None
    a = dict(**inputs(rows), x=x, geom=geom, start=start)
    files = [home / "banco" / k / "raw" / (key + ".npz") for key in keys]
    raw = np.concatenate(list(assemble(files, x, start))).astype("e")

    (T / "contraste").mkdir(exist_ok=True)
    np.save(T / "contraste" / ((label or ("Y" + k)) + ".npy"), summary(raw))
    return m, raw, a, profile(raw, a["base"]), previous(a)


def prepare(name):
    verify()
    folder = T / "entradas"
    folder.mkdir(exist_ok=True)
    path = folder / (name + ".npz")
    if path.exists():
        return
    if name in ARCHIVE:
        a = dict(np.load(LAST / "entradas" / path.name))
        m = read(LAST / "entradas" / (name + ".json"))
        ratio = np.load(LAST / "contraste" / (name + ".npy"))
    else:
        assert name in TRIAL + [EXTRA]
        m, raw, a, v, p = fresh(
            name[1:], T / "confirmacion" if name == EXTRA else T, name
        )
        pred = batch(a, v, p)
        for r in m:
            e = pred[r["index"]] if r["index"] is not None else {}
            r["244"] = e.get("244")
        fields, aux = obs(raw)
        a.update(
            pred244=np.array([bool(r["244"]) for r in pred]),
            date244=np.array(
                [
                    r["244"]["t90"] if r["244"] else a["base"][i]
                    for i, r in enumerate(pred)
                ]
            ),
            q238=p["tests"],
            green=v["margin"],
            quality=v["available"],
            fields=fields,
            aux=aux,
        )
        ratio = np.load(T / "contraste" / (name + ".npy"))
    data = state(a, ratio)
    rows = [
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
    write(folder / (name + ".json"), rows)
    tmp = folder / (name + ".tmp.npz")
    np.savez(tmp, **data)
    tmp.replace(path)
    print(name, len(rows), len(data["t"]), flush=True)


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        for k in ARCHIVE if name == "archivo" else TRIAL if name == "nuevo" else [name]:
            prepare(k)
