"""Entradas y comparadores previos. La referencia latente solo acompaña a la tabla de auditoría."""

from rutas246 import T, LAST, PRIOR, EARLIER, read, write
from datos240 import assemble
from preparar239 import standard, inputs, BANKS
from preparar245 import previous, OLD, NEW
from lector244 import batch
from verde240 import profile
from color247 import obs
from sello244 import verify
import numpy as np

ARCHIVE = OLD + NEW
TRIAL = ["X" + k for k in BANKS]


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
    from contraste248 import summary

    (T / "contraste").mkdir(exist_ok=True)
    np.save(T / "contraste" / ((label or ("X" + k)) + ".npy"), summary(raw))
    return m, raw, a, profile(raw, a["base"]), previous(a)


def split(path):
    with np.load(path) as z:
        a = {n: z[n] for n in z if n[:2] not in ("v_", "p_")}
        v = {n[2:]: z[n] for n in z if n.startswith("v_")}
        p = {n[2:]: z[n] for n in z if n.startswith("p_")}
    return a, v, p


def prepare(name):
    folder = T / "entradas"
    folder.mkdir(exist_ok=True)
    dest = folder / (name + ".npz")
    if dest.exists():
        return
    verify()
    new = name in TRIAL or name == "Zestres"
    if new:
        m, raw, a, v, p = fresh(
            name[1:], T / "confirmacion" if name == "Zestres" else T, name
        )
    else:
        assert name in ARCHIVE
        raw = np.load(LAST / "reticula" / (name + ".npy"), mmap_mode="r")
        a, v, p = split(LAST / "entradas" / (name + ".npz"))
        m = read(LAST / "entradas" / (name + ".json"))
    pred = batch(a, v, p)
    fields, aux = obs(raw)
    records = []
    if not new:
        archive = read(PRIOR / "lecturas" / (name + ".json"))
    for j, r in enumerate(m):
        i = r["index"]
        e = pred[i] if i is not None else {}
        meta = {
            k: r[k]
            for k in (
                "key",
                "seed",
                "bank",
                "T",
                "start",
                "slot",
                "contrast",
                "index",
                "232",
            )
        }
        meta.update({k: e.get(k) for k in ("238", "244")})
        if not new:
            u = archive[j]
            assert all(u[k] == r[k] for k in ("key", "seed", "T", "232"))
            for k in ("238", "244"):
                assert bool(e.get(k)) == bool(u[k])
                if u[k]:
                    assert abs(e[k]["t90"] - u[k]["t90"]) < 0.001
        records.append(meta)
    yes = np.array([r["244"] is not None for r in pred])
    clock = np.array(
        [r["244"]["t90"] if r["244"] else a["base"][i] for i, r in enumerate(pred)]
    )
    verify()
    write(folder / (name + ".json"), records)
    tmp = folder / (name + ".tmp.npz")
    np.savez(
        tmp,
        **a,
        pred244=yes,
        date244=clock,
        risks244=np.array([r["riesgos"] for r in pred]),
        q238=p["tests"],
        green=v["margin"],
        quality=v["available"],
        fields=fields,
        aux=aux,
    )
    tmp.replace(dest)
    print(name, len(raw), len(m), flush=True)


def development():
    from calibrar244 import stage
    from regla244 import combine

    r = read(PRIOR / "Regla244.json")
    d = dict(np.load(EARLIER / "desarrollo.npz"))
    f = dict(np.load(LAST / "ajuste.npz"))
    assert np.array_equal(d["t"], f["target"])
    previous = stage()
    take, date, _, _ = combine(f, f["cv"], previous, r)
    log = read(PRIOR / "Desarrollo244.json")["candidate"]
    assert take.sum() == log["valid"] + log["fp"]
    v = np.load(LAST / "verde.npz")
    d.update(
        pred244=take,
        date244=np.where(take, date, d["base"]),
        q238=previous["tests"],
        green=v["margin"],
        quality=v["available"],
        **dict(np.load(T / "color.npz")),
    )
    return d


if __name__ == "__main__":
    import torch, sys

    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        for k in ARCHIVE if name == "archivo" else TRIAL if name == "nuevo" else [name]:
            prepare(k)
