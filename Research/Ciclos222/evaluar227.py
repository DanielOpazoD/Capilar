"""Etiquetar los resultados tras ejecutar la política congelada. Ningún gemelo entra al modelo."""

import sys
import numpy as np
import torch
from rutas222 import ROOT, T, A, BUILD, PRIOR, read, write
from sello226 import verify, digest
from lector226 import emit, process
from datos186 import transform

KEYS = ("214", "220", "226")


def compact(r, full=False):
    keys = [
        "key",
        "seed",
        "T",
        "start",
        "slot",
        "bank",
        "contrast",
        "sha",
        "rgbSHA",
        "limit",
        "route226",
        *KEYS,
    ]
    if full:
        keys += [
            "proposal214",
            "proposal",
            "checks226",
            "proposal226",
            "confidence",
            "score214",
            "forecast",
        ]
    return {k: r[k] for k in keys if k in r}


def empty(reason):
    return dict.fromkeys(KEYS) | dict(route226=reason)


def one(name, home):
    with np.load(home / f"previo{name}.npz") as f:
        keys = f["keys"].tolist()
        x = transform(f["atlas"])
        a = {k: f[k] for k in f.files if k not in ("keys", "atlas")}
    rows = read(home / "banco" / name / "Lecturas.json")
    rr = [r for r in rows if r["idx"] is not None]
    assert [r["key"] for r in rr] == keys
    geom = [bool((r["diagnostic"]["anatomy"] or {}).get("accepted")) for r in rr]
    out = emit(a, x, geom, [r["onset"] for r in rr])
    lookup = dict(zip(keys, out, strict=True))

    contrasts = (
        {r["key"]: r["tissue81"] for r in read(home / "banco/estres/reto.json")}
        if name == "estres"
        else {}
    )
    for r in rows:
        d = {k: r[k] for k in ("key", "seed", "T", "start", "slot", "idx")}
        d.update(bank=name, contrast=contrasts.get(r["key"]))
        d.update(lookup.get(r["key"], empty("sin seguimiento")))
        yield d


def trial(name, home):
    new = name != "regresion"
    base = home / name if new else A / "contraste"
    rows = read(base / "Manifiesto.json")
    arrays = {k: [] for k in ["raw", "x", "h", "g", "onset"]}
    keys = []
    lookup = {}
    for r in rows:
        k = r["key"]
        assert digest(base / "reto/clips" / (k + ".mp4")) == r["sha"]
        with np.load(base / "registro" / (k + ".npz")) as f:
            assert f["digest"].item() == r["sha"]
            reason = f["reason"].item()
            if reason != "ok":
                lookup[k] = empty(reason)
                continue
            keys.append(k)
            for col in arrays:
                arrays[col].append(f[col])
    for i in range(0, len(keys), 64):
        out = process(*(np.stack(v[i : i + 64]) for v in arrays.values()))
        lookup.update(dict(zip(keys[i : i + 64], out, strict=True)))
    for r in rows:
        item = {k: r[k] for k in ("key", "seed", "T", "start", "slot")}
        item.update(
            bank=name,
            sha=r["sha"],
            crf=r.get("crf"),
            rgbSHA=r.get("rgbSHA"),
            contrast=r["tissue81"],
            group=r.get("group"),
            law=r.get("law"),
        )
        item.update(lookup[r["key"]])
        item.update(limit=1 - r["ceiling"] if new else None)
        yield item


def save(name, iterator, full=False, compare=None):
    f = ROOT / (name + ".json")
    if f.exists():
        raise FileExistsError(f)
    rows = [compact(r, full) for r in iterator]
    if compare is not None:
        assert len(rows) == len(compare)
        for a, b in zip(rows, compare):
            assert a["key"] == b["key"] and a["T"] == b["T"]
            for k in KEYS[:-1]:
                assert bool(a[k]) == bool(b[k])
                if a[k]:
                    assert abs(a[k]["t90"] - b[k]["t90"]) < 0.001
    verify()
    write(f, rows)
    print(name, len(rows), flush=True)


if __name__ == "__main__":
    verify()
    torch.set_num_threads(1)
    mode = sys.argv[1]
    banks = ("173", "deriva", "estres")
    if mode == "185":
        save("R185", trial("regresion", A), compare=read(PRIOR / "R185.json"))
    elif mode in ("203", "209", "215", "221"):
        home = BUILD / f"ciclos{int(mode) - 5}"
        old = (
            read(PRIOR / f"R{mode}.json")
            if mode != "221"
            else [r for bank in banks for r in read(PRIOR / f"N{bank}.json")]
        )
        save("R" + mode, (r for bank in banks for r in one(bank, home)), compare=old)
        if mode in ("215", "221"):
            for lab in ("frontera", "fina", "fuerte"):
                prefix = "N" if mode == "221" else "R215"
                save(
                    "R" + mode + lab,
                    trial(lab, home),
                    compare=read(PRIOR / (prefix + lab + ".json")),
                )
    elif mode in banks:
        save("N" + mode, one(mode, T), True)
    else:
        raise ValueError(mode)
