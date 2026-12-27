"""Inferencia sobre perfiles de archivo. No calcula todavía el permiso para entregar una cifra."""

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from banco330 import OLD, historical
from senal331 import BUILD, ROOT, evidence, optical

DIR = BUILD / "scores"
FIT = (
    "frontera317",
    "examen317",
    "confirmacion317",
    "N173",
    "Nderiva",
    "Nestres",
    "E173",
    "Ederiva",
    "Eestres",
)
SELECT = ("frontera323", "examen323", "confirmacion323", "P173", "Pderiva", "Pestres")
CAL = ("X173", "Xderiva", "Xestres", "Y173", "Yderiva", "Yestres")
PRIOR = FIT + SELECT + CAL
SERIES = ("frontera", "codec", "examen")


def records():
    keys = sorted(p.stem for p in (OLD / "resultados").glob("*.json"))
    assert len(keys) == 72 and set(PRIOR) <= set(keys)
    return list(PRIOR) + sorted(set(keys) - set(PRIOR))


def fingerprint():
    x = hashlib.sha256()
    for p in [
        ROOT / "train330.py",
        ROOT / "senal331.py",
        ROOT / "banco330.py",
        ROOT / "archivo333.py",
        *[ROOT / f"nube/pesos/color{i}.npz" for i in range(8)],
    ]:
        x.update(p.read_bytes())
    return x.hexdigest()


def build(a, rows, ids):
    ordered = [None] * len(a["t"])
    for i, r in zip(ids, rows, strict=True):
        if i >= 0:
            assert ordered[i] is None
            ordered[i] = {k: r[k] for k in ("244", "316")}
        else:
            assert not r["244"] and not r["316"]
    return attach(a, ordered)


def attach(a, prior):
    z = evidence(optical(a))
    assert len(prior) == len(z["t"])
    z["light"] = np.array([bool(r["244"]) and not r["316"] for r in prior], bool)
    z["t"] = z["t"].astype(float)
    for i, r in enumerate(prior):
        tick = r["244"]
        if bool(tick) != bool(z["admitted"][i]):
            raise ValueError("Referencia incompatible")
        if tick:
            if abs(tick["t90"] - z["t"][i]) > 1e-5:
                raise ValueError("Fecha incompatible")
            z["t"][i] = tick["t90"]
    return z


def run(name):
    dst = DIR / f"{name}.npz"
    if not dst.exists():
        rows, a, ids = historical(name)
        z = build(a, rows, ids)
        tmp = dst.with_suffix(".tmp.npz")
        np.savez(tmp, ids=ids, keys=[r["key"] for r in rows], **z)
        tmp.replace(dst)
    return name


def load(name):
    rows = json.loads((OLD / "resultados" / (name + ".json")).read_text())
    with np.load(DIR / f"{name}.npz", allow_pickle=False) as f:
        z = dict(f)
    assert z.pop("keys").tolist() == [r["key"] for r in rows]
    return rows, z.pop("ids"), z


def dev():
    arrays = []
    d = []
    for name in PRIOR:
        rows, ids, z = load(name)
        arrays.append(z)
        group = "fit" if name in FIT else "select" if name in SELECT else "cal"
        labels = [None] * len(z["t"])
        for r, i in zip(rows, ids, strict=True):
            if i >= 0:
                seed = int(r["seed"])
                role = "cal" if name == "frontera323" and seed >= 26906065 else group
                labels[i] = (r["T"] if r["T"] is not None else np.nan, seed, role)
        d.extend(labels)
    t, h, g = zip(*d, strict=True)
    t, h, g = np.asarray(t), np.asarray(h), np.asarray(g)
    assert sum(len(np.unique(h[g == v])) for v in np.unique(g)) == len(np.unique(h))
    return {k: np.concatenate([z[k] for z in arrays]) for k in arrays[0]}, t, h, g


if __name__ == "__main__":
    from sello328 import verify

    verify()
    DIR.mkdir(exist_ok=True)
    tag = DIR / "version"
    fp = fingerprint()
    if not tag.exists():
        tag.write_text(fp)
    assert tag.read_text() == fp
    with ProcessPoolExecutor(7) as pool:
        jobs = [pool.submit(run, name) for name in records()]
        for i, f in enumerate(as_completed(jobs), 1):
            print(i, f.result(), flush=True)
    assert fp == fingerprint()
    verify()
