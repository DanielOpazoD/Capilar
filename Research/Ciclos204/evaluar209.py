"""Lector congelado. La verdad de la simulación se incorpora al terminar la predicción."""

import numpy as np
import torch
from rutas204 import ROOT, U, V, A, read, write
from datos186 import transform
from lector208 import emit, process
from comparar209 import evaluate, KEYS
from sello208 import verify, digest


def empty(reason):
    return dict.fromkeys(KEYS) | dict(route208=reason)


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
    from datos204 import labels

    latent = labels(home / "banco" / name, [r["key"] for r in rows])
    contrasts = (
        {r["key"]: r["tissue81"] for r in read(home / "banco/estres/reto.json")}
        if name == "estres"
        else {}
    )
    for r in rows:
        d = {k: r[k] for k in ("key", "seed", "T", "start", "slot", "idx")}
        d.update(bank=name, contrast=contrasts.get(r["key"]))
        d.update(lookup.get(r["key"], empty("sin seguimiento")))
        tag = latent[r["key"]]
        d.update(near=bool(tag[0]), tail=tag[-5:].tolist() if tag[1] else None)
        yield d


def trial(new):
    base = U / "frontera" if new else A / "contraste"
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
            bank="frontera" if new else "regresión",
            contrast=r["tissue81"],
            group=r.get("group"),
            law=r.get("law"),
        )
        item.update(lookup[r["key"]])
        item.update(limit=1 - r["ceiling"] if new else None)
        yield item


if __name__ == "__main__":
    verify()
    torch.set_num_threads(1)
    if (ROOT / "Lecturas.json").exists():
        raise FileExistsError("Examen ejecutado")
    rows = []
    for name in ("173", "deriva", "estres"):
        rows.extend(one(name, U))
        print("leídas", len(rows), flush=True)
    extra = list(trial(True))
    reg = list(trial(False))
    historical = []
    for name in ("173", "deriva", "estres"):
        for row in one(name, V):
            historical.append(
                {
                    k: row.get(k)
                    for k in [
                        "key",
                        "seed",
                        "T",
                        "start",
                        "bank",
                        "slot",
                        "route208",
                        "score208",
                        "score202",
                        *KEYS,
                    ]
                }
            )
    verify()
    results = evaluate(rows, extra, reg, historical)
    for name, data in [
        ("Lecturas", rows),
        ("Frontera", extra),
        ("Regresion", reg),
        ("Historico", historical),
        ("Resultado", results),
    ]:
        write(ROOT / (name + ".json"), data)
    print("Finalizado")
