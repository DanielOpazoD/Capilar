"""Repetir comparadores antes del lector candidato y separar observaciones de las etiquetas."""

import sys
import numpy as np
import torch
from rutas234 import PRIOR, LAST, T, A, BUILD, read, write
from datos186 import transform
from atlas181 import detail
from lector232 import emit, process
from sello232 import verify, digest
from reloj178 import clocks

BASE = ("220", "226", "232")
BANKS = ("173", "deriva", "estres")
ARCHIVE = ["185", "203", "209", "215", "221", "227", "233", "extra"] + [
    k + s for k in ("215", "221") for s in ("frontera", "fina", "fuerte")
]


def inputs(out):
    def v(key):
        return np.asarray([r[key] for r in out])

    return dict(
        t2=v("proposal"),
        s=v("score214"),
        z=v("confidence"),
        clocks=v("dates"),
        old=v("forecast"),
        u=v("checks232"),
        base=v("proposal232"),
        c=np.array([bool(r["220"]) for r in out]),
        h=np.array([bool(r["226"]) for r in out]),
        admitted=np.array([bool(r["232"]) for r in out]),
    )


def process_blocks(raw, x, h, g, onset):
    rows = []
    for i in range(0, len(raw), 64):
        rows += process(*(v[i : i + 64] for v in (raw, x, h, g, onset)))
    return rows, transform(detail(raw))


def load_trial(label):
    home = (
        A / "contraste"
        if label == "185"
        else BUILD / f"ciclos{int(label[:3]) - 5}" / label[3:]
    )
    manifest = read(home / "Manifiesto.json")
    arrays = {k: [] for k in ("raw", "x", "h", "g", "onset")}
    keys = []
    meta = []
    for r in manifest:
        k = r["key"]
        assert digest(home / "reto/clips" / f"{k}.mp4") == r["sha"]
        meta.append(
            {v: r[v] for v in ("key", "T", "seed", "start", "slot", "sha")}
            | dict(bank=label, contrast=r["tissue81"], rgbSHA=r.get("rgbSHA"))
        )
        with np.load(home / "registro" / f"{k}.npz") as f:
            assert f["digest"].item() == r["sha"]
            if f["reason"].item() != "ok":
                continue
            keys.append(k)
            for col in arrays:
                arrays[col].append(f[col])
    data = [np.stack(v) for v in arrays.values()]
    rows, x = process_blocks(*data)
    return meta, keys, rows, x, np.ones(len(x), bool), data[-1]


def standard(k, home, extra=False):
    folder = home / ("extra" if extra else "banco") / k
    manifest = read(folder / "Lecturas.json")
    rr = [r for r in manifest if r["idx"] is not None]
    keys = [r["key"] for r in rr]
    geom = np.asarray(
        [bool((r["diagnostic"]["anatomy"] or {}).get("accepted")) for r in rr]
    )
    starts = np.asarray([r["onset"] for r in rr])
    contrasts = (
        {r["key"]: r["tissue81"] for r in read(folder / "reto.json")}
        if k == "estres" and not extra
        else {}
    )
    meta = [
        {v: r[v] for v in ("key", "T", "seed", "start", "slot")}
        | dict(bank=k, contrast=contrasts.get(r["key"]))
        for r in manifest
    ]
    if extra:

        def raw(row):
            with np.load(folder / "raw" / (row["key"] + ".npz")) as f:
                return f["x"]

        data = np.load(folder / "x.npy")
        data[:, :, :178] = 0
        ok = [r for r, v in zip(rr, geom) if v]
        rows, x = process_blocks(
            np.stack([raw(r) for r in ok]), data[geom], *clocks(ok), starts[geom]
        )
        return meta, [r["key"] for r in ok], rows, x, geom[geom], starts[geom]
    with np.load(home / f"previo{k}.npz") as f:
        assert keys == f["keys"].tolist()
        x = transform(f["atlas"])
        a = {k: f[k] for k in f.files if k not in ("keys", "atlas")}
    rows = emit(a, x, geom, starts)
    return meta, keys, rows, x, geom, starts


def cache(label):
    verify()
    if label in BANKS:
        items = [standard(label, T)]
        previous = None
    elif label == "extra":
        items = [standard(k, LAST, True) for k in ("173", "estres")]
        previous = read(PRIOR / "ExtraLotes.json")
    else:
        previous = (
            sum([read(PRIOR / f"N{k}.json") for k in BANKS], [])
            if label == "233"
            else read(PRIOR / f"R{label}.json")
        )
        if label == "185" or len(label) > 3:
            items = [load_trial(label)]
        else:
            items = [standard(k, BUILD / f"ciclos{int(label) - 5}") for k in BANKS]
    meta, keys, out, x, g, start = zip(*items)
    meta = sum(meta, [])
    keys = sum(keys, [])
    out = sum(out, [])
    idx = {k: i for i, k in enumerate(keys)}
    assert len(keys) == len(idx) == len(out)
    for r in meta:
        i = idx.get(r["key"])
        r["index"] = i
        for k in BASE:
            r[k] = out[i][k] if i is not None else None
    if previous is not None:
        for r, v in zip(meta, previous, strict=True):
            assert r["key"] == v["key"] and r["T"] == v["T"]
            for k in BASE:
                assert bool(r[k]) == bool(v[k]), (r["key"], k)
                if r[k]:
                    assert abs(r[k]["t90"] - v[k]["t90"]) < 0.001
    folder = T / "base"
    folder.mkdir(exist_ok=True)
    np.savez(
        folder / f"{label}.npz",
        x=np.concatenate(x),
        geom=np.concatenate(g),
        start=np.concatenate(start),
        **inputs(out),
    )
    write(folder / f"{label}.json", meta)
    print("Comparadores verificados", label, len(meta), len(keys), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for name in ARCHIVE if sys.argv[1] == "archivo" else sys.argv[1:]:
        cache(name)
