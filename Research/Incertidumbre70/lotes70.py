"""Predicciones y respuestas físicas en archivos separados. El modelo solo recibe observaciones."""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import banco69
import inferir69
import numpy as np
import torch
from banco63 import pool_init
from banco68 import ROOT as HIST
from banco_lectura69 import read
from capas66 import save, sha
from confirmar69 import FRESH, guard
from muestras69 import HISTORY, groups

import inferir70
from banco70 import ROOT, SETS, TEST
from paquete70 import teacher

OLD = banco69.ROOT
PAST = ["69-" + name for name in ("examen", "replica", "serieA", "serieB")] + [
    "68-" + k for k in HISTORY
]
DEV = ("69-ajuste", "69-verifica", "verifica", "piloto", "calibra", "69-limites")


def source(name):
    if name.startswith("69-"):
        key = name[3:]
        return OLD, key, {**banco69.SETS, **FRESH}[key]
    if name.startswith("68-"):
        key = "h-" + name[3:]
        return OLD, key, groups(key)[1]
    return ROOT, name, SETS[name]


def table(name):
    root, key, ids = source(name)
    if name.startswith("68-"):
        root, key = HIST, key[2:]
    rows = read(root / (key + ".json"))
    if key in FRESH:
        base = (
            root
            / "confirmacion"
            / ("examen-completo.json" if key == "serieA" else "replica-completo.json")
        )
    else:
        base = root / (key + "-previo.json")
    if name in (*PAST, *TEST):
        assert base.exists(), base
    priors = read(base) if base.exists() else [dict(key=r["key"], event=None) for r in rows]
    predictions = read(archive(name))
    for r, prev, p in zip(rows, priors, predictions, strict=True):
        assert r["key"] == prev["key"] == p["key"]
        yield r, prev["event"], p


def archive(name):
    return ROOT / (name + "-red.json")


def run(name, models, oldnets):
    root, key, ids = source(name)
    folder = root / "puntos" / key
    index = read(folder / "index.json")
    assert index["tests"][0] == "nuevo" and index["code"] == sha(banco69.HERE / "reposo69.py")
    votes = (
        read(root / (key + "-votos.json"))
        if root == OLD and (root / (key + "-votos.json")).exists()
        else None
    )
    out = []
    for j in range(0, len(ids), 10):
        batch = []
        for seed in ids[j : j + 10]:
            with np.load(folder / f"{seed}.npz", allow_pickle=False) as f:
                batch.append({k: v[:, 0] for k, v in f.items()})
        x = {k: np.concatenate([b[k] for b in batch]) for k in batch[0]}
        assert set(x) == {"rgb", "ref", "vis", "clean"}
        a = inferir70.predict(models, x)
        b = inferir69.predict(oldnets, x) if votes is None else [None] * len(a)
        for c, v in zip(a, b, strict=True):
            i = len(out)
            record = index["rows"][i]
            if votes is not None:
                assert votes[i]["key"] == record["key"]
                v = votes[i]["nuevo"]
            if record["nuevo"] != "ok":
                v = c = None
            else:
                v.update({k: record[k] for k in ("start", "stable", "support", "delta")})
            out.append(dict(key=record["key"], state=record["nuevo"], reference=v, signal=c))
    assert len(out) == len(index["rows"])
    save(archive(name), out)
    print(name, len(out), flush=True)


def truth(name):
    return ROOT / (name + "-profesor.npz")


def targets(name):
    root, key, ids = source(name)
    assert name in (*TEST, *DEV)
    with ProcessPoolExecutor(5, initializer=pool_init) as pool:
        replies = pool.map(teacher, [(root == OLD, key, s) for s in ids])
        y = np.concatenate([u["truth"] for u in replies])
    index = read(root / "puntos" / key / "index.json")
    np.savez(
        truth(name),
        keys=np.asarray([v["key"] for v in index["rows"]]),
        d=y[:, -3:, 13].mean(1),
        g=y[:, -3:, 28].mean(1),
        path=y[:, :, 28],
    )
    print("objetivos", name, len(y), flush=True)


if __name__ == "__main__":
    guard()
    args = sys.argv[1:]
    if "--verdad" in args:
        for name in args[1:]:
            if not truth(name).exists():
                while not (source(name)[0] / "puntos" / source(name)[1] / "index.json").exists():
                    time.sleep(3)
                targets(name)
    else:
        torch.set_num_threads(4)
        m = inferir70.load()
        b = inferir69.load()
        if "--pruebas" in args:
            from politica70 import checked

            checked()
            args = list(TEST) + PAST
        for name in args:
            if name not in DEV:
                from politica70 import checked

                checked()
            if not archive(name).exists():
                run(name, m, b)
