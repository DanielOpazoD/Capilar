"""Entrenar la fusión solo en tomas generales de e658 y f658 o extraer sin etiquetas."""

import argparse
import json
import os
from pathlib import Path

import numpy as np
import optica659 as opt

import banco660 as b
import color660 as c

FIT = ("e658", "f658")
CALIBRATION = ("g659", "h659")
CACHE = b.WORK / "color660"


def networks(args, device):
    from inferir654 import predict
    from reconstruir610 import restore

    return restore(*args, device=device)[1]["red"], predict(*args, device=device)[2]


def batches(bank, device, cache=False):
    """Una observación aislada por fila. Las cachés son opcionales y solo de desarrollo."""
    if bank not in b.PLAN:
        raise ValueError("Banco no registrado")
    path = CACHE / f"{bank}.npy"
    source = None
    if cache and bank[:4] in b.DEV and path.is_file():
        source = np.load(path, mmap_mode="r", allow_pickle=False)
        if source.shape != (b.PLAN[bank][1] * 8, 2, 101, 13, 3):
            raise ValueError("Caché óptica incompleta")
    j = 0
    for args in b.blocks(bank, size=256):
        n = len(args[0])
        if source is not None:
            old, new = source[j : j + n, 0], source[j : j + n, 1]
        else:
            old, new = networks(args, device)
        yield old, new, *args
        j += n
    if j != b.PLAN[bank][1] * 8:
        raise ValueError("Faltan observaciones")


def reference(split):
    ids = opt.seeds(*b.SPLITS[split])
    file = opt._cache(b.WORK, split)
    if split in b.DEV and opt._cache(opt.WORK, split).is_file():
        file = opt._cache(opt.WORK, split)
    if not file.exists():
        file.parent.mkdir(exist_ok=True, parents=True)
        target, code = zip(*(opt.truth(seed) for seed in ids), strict=True)
        tmp = file.with_suffix(".tmp.npz")
        np.savez(tmp, seeds=ids, target=np.stack(target), digest=code)
        tmp.replace(file)
    return ids, *opt._reference(file, ids)


def supervised(bank, device, cache=False):
    split = bank[:4]
    ids, targets, codes = reference(split)
    rows = b.rows(bank)
    current = [(r["grupo"], r["caso"]) for r in rows if r["origen"] == "general"]
    if current != [(seed, case) for seed in ids for case in opt.CASES]:
        raise ValueError("La observación no coincide con el objetivo")
    selected = np.array([r["origen"] == "general" for r in rows])
    j = taken = 0
    for batch in batches(bank, device, cache):
        n = len(batch[0])
        mask = selected[j : j + n]
        j += n
        if not mask.any():
            continue
        if np.any(mask.reshape(-1, 8) != mask[::8, None]):
            raise ValueError("Familia incompleta")
        args = tuple(a[mask] for a in batch)
        size = len(args[0])
        if bank.endswith("base"):
            for k in range(0, size, 8):
                if opt._digest(args[2][k : k + 8]) != codes[(taken + k) // 8]:
                    raise ValueError("Semillas de prueba desalineadas")
        goal = targets[taken // 8 : (taken + size) // 8].reshape(size, 101, 13, 3)
        yield args, goal
        taken += size
    if taken != len(ids) * 8:
        raise ValueError("Faltan familias")


def slopes(old, target, delta):
    """Subgradiente del MAE en cada punto de mezcla, normalizado por la discrepancia."""
    shift = delta[:, :, None, :]
    residual = old.astype(float) - target
    mass = np.abs(delta).mean((1, 2))
    d = np.column_stack(
        [(np.sign(residual + w * shift) * shift).mean((1, 2, 3)) for w in c.KNOTS]
    )
    return d / np.maximum(mass[:, None], 1e-12), mass


def training_data(bank, device, cache=False):
    if bank not in {p + k for p in FIT for k in b.CAMERAS}:
        raise ValueError("Partición excluida del ajuste de color")
    parts = []
    for args, target in supervised(bank, device, cache):
        x, _, delta = c.design(*args)
        parts.append((x, *slopes(args[0], target, delta)))
    print(bank, "ajuste", flush=True)
    return [np.concatenate(v) for v in zip(*parts, strict=True)]


def fit(path, device, cache=False):
    from entrenar_selector630 import export
    from sklearn.ensemble import HistGradientBoostingRegressor

    names = [p + k for p in FIT for k in b.CAMERAS]
    data = [training_data(bank, device, cache) for bank in names]
    x, d, mass = [np.concatenate(v) for v in zip(*data, strict=True)]
    positive = mass > 1e-8
    x, d, mass = x[positive], d[positive], mass[positive]
    trees = []
    for i, w in enumerate(c.KNOTS):
        reg = HistGradientBoostingRegressor(
            learning_rate=0.085,
            max_iter=96,
            max_leaf_nodes=12,
            min_samples_leaf=60,
            l2_regularization=4,
            early_stopping=False,
            random_state=660,
        )
        reg.fit(x, d[:, i], sample_weight=mass / mass.mean())
        trees.append(export(reg, x, reg.predict(x)))
        print("Peso", w, "exportado", flush=True)
    card = {
        "version": 660,
        "fields": c.OBS,
        "knots": c.KNOTS,
        "banks": names,
        "origin": "general",
        "n": len(x),
        "trees": trees,
    }
    with path.open("x") as f:
        json.dump(card, f, separators=(",", ":"), allow_nan=False)


def extract(bank, device, cache=False):
    results = np.concatenate(
        [c.combine(*args)[2] for args in batches(bank, device, cache)]
    )
    dest = b.WORK / f"{bank}_color.npy"
    tmp = dest.with_suffix(".tmp.npy")
    np.save(tmp, results, allow_pickle=False)
    tmp.replace(dest)
    print(bank, results.shape, flush=True)


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default=os.getenv("CAPILAR_654", "cpu"))
    parser.add_argument("--cache-dev", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--extraer", nargs="+", choices=b.SPLITS)
    group.add_argument("--destino", type=Path, default=b.WORK / "PesosColor660.json")
    args = parser.parse_args()
    if args.extraer:
        for split in args.extraer:
            for camera in b.CAMERAS:
                extract(split + camera, args.device, args.cache_dev)
    else:
        fit(args.destino, args.device, args.cache_dev)
