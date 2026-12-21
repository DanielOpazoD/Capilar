"""Aplicar pesos sellados a videos nuevos sin identificadores de anatomía ni tiempos reales como entradas."""

import numpy as np
import torch
from datos192 import ROOT, W, A, read, write
from datos186 import transform
from lector196 import emit, process
from comparar197 import examine, experiments, KEYS
from sello196 import verify, digest


def empty(reason):
    return dict.fromkeys(KEYS) | dict(route196=reason)


def one(name):
    with np.load(W / f"previo{name}.npz") as f:
        keys = f["keys"].tolist()
        x = transform(f["atlas"])
        a = {k: f[k] for k in f.files if k not in ("keys", "atlas")}
    rows = read(W / "banco" / name / "Lecturas.json")
    rr = [r for r in rows if r["idx"] is not None]
    assert [r["key"] for r in rr] == keys
    geom = [bool((r["diagnostic"]["anatomy"] or {}).get("accepted")) for r in rr]
    preds = emit(a, x, geom, [r["onset"] for r in rr])
    lookup = dict(zip(keys, preds, strict=True))
    contrasts = (
        {r["key"]: r["tissue81"] for r in read(W / "banco/estres/reto.json")}
        if name == "estres"
        else {}
    )
    for r in rows:
        d = {k: r[k] for k in ("key", "seed", "T", "start", "slot", "idx")}
        d.update(bank=name, contrast=contrasts.get(r["key"]))
        d.update(lookup.get(r["key"], empty("sin seguimiento")))
        yield d


def trial(new):
    base = W / "continuo/transferencia" if new else A / "contraste"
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
        predictions = process(*(np.stack(v[i : i + 64]) for v in arrays.values()))
        lookup.update(dict(zip(keys[i : i + 64], predictions, strict=True)))
    for r in rows:
        item = {k: r[k] for k in ("key", "seed", "T", "start", "slot")}
        item.update(
            bank="transferencia" if new else "regresión",
            contrast=r["tissue81"],
            group=r.get("group"),
            law=r.get("law"),
        )
        item.update(lookup[r["key"]])
        yield item


if __name__ == "__main__":
    verify()
    torch.set_num_threads(1)
    if (ROOT / "Lecturas.json").exists():
        raise FileExistsError("Ya se ejecutó el examen")
    rows = []
    for name in ("173", "deriva", "estres"):
        rows.extend(one(name))
        print("leídas", len(rows), flush=True)
    extra = list(trial(True))
    reg = list(trial(False))
    verify()
    for key, data in [("Lecturas", rows), ("Transferencia", extra), ("Regresion", reg)]:
        write(ROOT / (key + ".json"), data)
    write(ROOT / "Resultado.json", examine(rows, extra, reg))
    write(ROOT / "Brazos.json", experiments(rows, extra))
    print("Examen 197 terminado")
