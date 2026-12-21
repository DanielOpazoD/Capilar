"""Lector congelado. La verdad de la simulación se incorpora al terminar la predicción."""

import numpy as np
import torch
from bases import ROOT, V, A, read, write
from datos186 import transform
from lector202 import emit, process, prefixes
from comparar203 import evaluate, KEYS
from sello202 import verify, digest


def empty(reason):
    return dict.fromkeys(KEYS) | dict(route202=reason)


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


def trial(new):
    base = V / "transferencia" if new else A / "contraste"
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
    alt = {}
    if new:
        with np.load(V / "registro/transfer.npz") as f:
            assert set(f["keys"]) <= set(lookup)
            alt = dict(
                zip(f["keys"].tolist(), prefixes(f["raw"], f["start"]), strict=True)
            )
    for r in rows:
        item = {k: r[k] for k in ("key", "seed", "T", "start", "slot")}
        item.update(
            bank="transferencia" if new else "regresión",
            contrast=r["tissue81"],
            group=r.get("group"),
            law=r.get("law"),
        )
        item.update(lookup[r["key"]])
        if new:
            item.update(alt.get(r["key"], dict(prefijo=None)))
        yield item


if __name__ == "__main__":
    verify()
    torch.set_num_threads(1)
    if (ROOT / "Lecturas.json").exists():
        raise FileExistsError("Examen ejecutado")
    rows = []
    for name in ("173", "deriva", "estres"):
        rows.extend(one(name, V))
        print("leídas", len(rows), flush=True)
    extra = list(trial(True))
    reg = list(trial(False))
    historical = []
    for name in ("173", "deriva", "estres"):
        for row in one(name, V.parent / "ciclos192"):
            historical.append(
                {
                    k: row[k]
                    for k in ["key", "seed", "T", "start", "bank", "slot", *KEYS]
                }
            )
    verify()
    results = evaluate(rows, extra, reg, historical)
    for name, data in [
        ("Lecturas", rows),
        ("Transferencia", extra),
        ("Regresion", reg),
        ("Historico", historical),
        ("Resultado", results),
    ]:
        write(ROOT / (name + ".json"), data)
    print("Finalizado")
