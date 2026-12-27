"""Lector congelado. La verdad de la simulación se incorpora al terminar la predicción."""

import numpy as np
import torch
from rutas210 import ROOT, T, U, V, A, read, write
from datos186 import transform
from lector214 import emit, process
from comparar215 import evaluate, KEYS
from sello214 import verify, digest


def empty(reason):
    return dict.fromkeys(KEYS) | dict(route214=reason)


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


def trial(name):
    new = name != "regresion"
    base = T / name if new else A / "contraste"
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


def compact(rows):
    keys = ["key", "seed", "T", "start", "bank", "slot", "route214", *KEYS]
    return [{k: r[k] for k in keys} for r in rows]


def historical(home):
    out = []
    for name in ("173", "deriva", "estres"):
        out.extend(compact(one(name, home)))
    return out


if __name__ == "__main__":
    from temporal215 import process as online

    verify()
    torch.set_num_threads(1)
    if (ROOT / "Lecturas.json").exists():
        raise FileExistsError("Examen ya ejecutado")
    rows = []
    for name in ("173", "deriva", "estres"):
        rows.extend(one(name, T))
        print("principal", len(rows), flush=True)
    panels = {}
    for name in ["frontera", "fina", "fuerte"]:
        panels[name] = list(trial(name))
        print(name, len(panels[name]), flush=True)
    reg = compact(trial("regresion"))
    p203 = historical(V)
    p209 = historical(U)
    sequential = online()
    verify()
    result = evaluate(rows, panels, reg, p203, p209, sequential)
    for k, v in dict(
        Lecturas=rows,
        Compresion=panels,
        Regresion=reg,
        Historico203=p203,
        Historico209=p209,
        Secuencial=sequential,
        Resultado=result,
    ).items():
        write(ROOT / (k + ".json"), v)
    print("Finalizado", flush=True)
