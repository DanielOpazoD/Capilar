"""Referencias congeladas y registros por película. Nunca pasa etiquetas a los modelos."""

import json
import os
import sys
from contextlib import contextmanager
from unittest.mock import patch

import inferir73
import numpy as np
import preparar73
import torch
from capas66 import save
from paquete71 import sensors
from politica70 import profile
from politica_b73 import propose, verify
from seleccion73 import records

from banco74 import COHORTS, HOME, TEST

PAST = ("inicial", "segunda", "examen", "repite", "repite2")
DEV = ("control", "ajuste")
NEW = ("mixto", "lento")
preparar73.BANKS["repite2"] = (preparar73.ROOT / "repite2", preparar73.NAMES)
FOLDERS = {k: v[0] for k, v in preparar73.BANKS.items()}
FOLDERS.update({k: HOME / k for k in COHORTS})
for k in COHORTS:
    preparar73.BANKS[k] = (FOLDERS[k], preparar73.NAMES)


def read(path):
    return json.loads(path.read_text())


def path(group, name):
    dest = HOME / "series"
    dest.mkdir(exist_ok=True)
    return dest / f"{group}-{name}.json"


@contextmanager
def origins(group):
    root = HOME if group in COHORTS else inferir73.ROOT
    with patch.object(inferir73, "ROOT", root), patch.object(preparar73, "ROOT", root):
        yield


def observed(v, s):
    if not v or not s:
        return None
    a = profile(v, s)
    w = s["sample"]
    return dict(
        drop=v["drop"],
        support=v["support"],
        regions=v["regions"],
        clip=v["clip"],
        stable=v["stable"],
        quality=v["visible"],
        delta=abs(v["delta"]),
        interrupted=v["interrupted"],
        initial=w["first"][0],
        noise=w["noise"][0],
        start=v["start"],
        snr=a["snr"],
        legacy=a["value"],
        t=a["t"],
        old=a["old"],
    )


def available(a):
    # Filtro de acceso de 74. Nunca exige que un reloj anterior marque al menos cinco segundos.
    return bool(
        a
        and not a["interrupted"]
        and a["support"] >= 10
        and a["regions"] >= 8
        and a["drop"] >= 0.20
        and a["clip"] <= 0.22
        and a["stable"] <= 2.75
        and a["quality"] >= 0.65
        and a["initial"] >= 2.0
        and a["legacy"] >= -1.0
    )


def quality(r, a):
    return bool(a and (r or available(a)))


def light_file(group, key):
    old = FOLDERS[group] / "reto" / (key + ".json")
    other = HOME / "luces" / group / (key + ".json")
    if group in COHORTS or read(old)["trial"]:
        return old
    if not other.exists():
        raise FileNotFoundError(other)
    return other


def raw(folder, name, seed, j):
    with np.load(folder / "puntos" / name / f"{seed}.npz", allow_pickle=False) as f:
        return sensors(f["native"][j, 0], f["clean"][j, 0], f["vis"][j, 0])


def summarize(r, p):
    old = r["old"]
    prev = old or propose(r["x"], r["startFound"])[0]
    a = observed(p.get("reference"), p.get("signal"))
    if a and r["startFound"] is not None:
        assert abs(a["start"] - r["startFound"]) < 1.0e-5
    retain = {
        k: r[k]
        for k in (
            "key",
            "T",
            "case",
            "mode",
            "start",
            "seed",
            "law",
            "glove",
            "name",
            "group",
        )
    }
    return dict(
        **retain,
        first=old,
        base=prev,
        q=a,
        entered73=r["x"] is not None,
        review73=prev["t90"] if prev else None,
    )


def bank(group, name, nets):
    folder = FOLDERS[group]
    pathout = path(group, name)
    if pathout.exists():
        return
    with origins(group):
        rows = list(records(group, name))
    allrows = []
    xs = []
    keys = []
    if name in TEST:
        info = read(folder / (name + "-lectores.json"))
        source = read(folder / (name + ".json"))
        assert len(rows) == len(info) == len(source)
    for j, r in enumerate(rows):
        key = r["key"]
        if name == "reto":
            loc = light_file(group, key)
            q = read(loc)
            assert q["old"] == r["old"] and q["seed"] == r["seed"]
        else:
            q = info[j]
            assert (
                source[j]["key"] == q["key"] == key and source[j]["seed"] == r["seed"]
            )
        a = summarize(r, q)
        if quality(a["base"], a["q"]):
            keys.append(key)
            xs.append(
                raw(folder, name, a["seed"], j % 6)
                if name != "reto"
                else np.load(loc.with_suffix(".npy"), allow_pickle=False)
            )
        allrows.append(a)
    cache(pathout, allrows, keys, xs, nets)


def cache(dest, rows, keys, xs, nets):
    payload = dict(zip(keys, xs, strict=True))
    originals = [
        r
        for r in rows
        if r["key"] in payload and r["first"] and r["first"]["t90"] >= 5.5
    ]
    if originals:
        batch = np.stack([payload[r["key"]] for r in originals])
        out = np.concatenate(
            [
                inferir73.predict(nets, batch[j : j + 40], stress=False)[:, 0]
                for j in range(0, len(batch), 40)
            ]
        )
        for r, y in zip(originals, out, strict=True):
            t = float(np.median(y[:, 1:3])) + r["q"]["start"] - r["first"]["onset"]
            if 0 < t <= 10:
                r["review73"] = t
    assert len(set(keys)) == len(xs)
    np.savez(
        dest.with_suffix(".npz"),
        x=np.asarray(xs, dtype="e").reshape(-1, 38, 13, 24),
        keys=np.array(keys, dtype="U54"),
    )
    save(dest, rows)
    print(dest.stem, len(rows), len(xs), flush=True)


def main():
    verify()
    torch.set_num_threads(int(os.getenv("TORCH_THREADS", "2")))
    nets = inferir73.load()
    for g in sys.argv[1:]:
        if g in COHORTS:
            with origins(g):
                inferir73.run(g, nets)
        for name in preparar73.NAMES:
            bank(g, name, nets)


if __name__ == "__main__":
    main()
