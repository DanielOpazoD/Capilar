"""Profesor óptico y transporte de las dos particiones autorizadas."""

import json
import time
from concurrent.futures import ProcessPoolExecutor

import banco69 as prev
import numpy as np
from banco63 import pool_init
from banco67 import material
from banco68 import atlas, design
from capas66 import save, sha
from reposo69 import GRID

from banco70 import HERE, ROOT, SETS, optical, series

SHAPE = {
    "rgb": (38, 40, 3),
    "ref": (40, 3),
    "clean": (38, 13, 6),
    "vis": (38, 13),
    "label": (5,),
    "truth": (38, 30),
}


def legacy(name, seed, src):
    other = name in ("serieB", "replica")
    scene = "desafio" if other and seed % 3 == 0 else "camara" if other else "entrena"
    for j, (cfg, h, stage, (kind, law, z, _), _) in enumerate(design(scene, seed)):
        if j == 6:
            break
        row = src[j]
        r = dict(
            cfg,
            case=kind,
            law61=law,
            virtual=z,
            goal=row["T"],
            limit61=0.105,
            fps=30,
            start=row["start"],
            amp=cfg["amp"] * row["amplitude"],
            atten69=row["atten"],
        )
        yield r, h, stage, row["amplitude"]


def teacher(pair):
    old, name, seed = pair
    root = prev.ROOT if old else ROOT
    folder = root / "puntos" / name
    src = json.loads((root / name / f"{seed}.json").read_text())
    obs = json.loads((folder / f"{seed}.json").read_text())
    cases = legacy(name, seed, src) if old else series(name, seed)
    t = np.arange(-1, 301) / 30.0
    out = []
    for (r, h, _, _), row, o in zip(cases, src, obs, strict=True):
        assert (
            row["key"] == o["key"]
            and row["case"] == r["case"]
            and row["law"] == r["law61"]
            and row["seed"] == seed
        )
        if not out:
            target = atlas(h, r)
            weights = material(h, r)[1]
            rest, coef = target
            full = rest + sum(coef[j].sum(1) * r["amp"] ** (j + 1) for j in range(3))

            def enc(a):
                return 255 * np.clip(a * r["atten69"], 0, 1) ** (1 / 2.2)

            amplitude = (enc(full) - enc(rest))[:, 1].mean()
        valid = o["nuevo"] == "ok"
        shift = o["start"] - row["start"] if valid else 0.0
        ix = np.rint(30 * (GRID[14:] + shift)).astype(int) + 1
        truth = optical(h, r, target, weights, t)
        label = [valid, row["T"] is not None, r["virtual"] - shift, r["case"] != "nulo", amplitude]
        out.append((label, truth[ix.clip(0, len(t) - 1)]))
    with np.load(folder / f"{seed}.npz", allow_pickle=False) as f:
        bank = {k: v[:, 0] for k, v in f.items()}
    bank["label"], bank["truth"] = (np.array(v, dtype="f") for v in zip(*out, strict=True))
    return bank


def pack():
    data, stats = {}, {}
    seen = set()
    with ProcessPoolExecutor(7, initializer=pool_init) as pool:
        for name in ("entrena", "verifica"):
            values = []
            for old in (True, False):
                root = prev.ROOT if old else ROOT
                ids = (prev.SETS if old else SETS)[name]
                assert seen.isdisjoint(ids)
                seen.update(ids)
                path = root / f"puntos/{name}/index.json"
                for _ in range(300):
                    if path.exists():
                        break
                    time.sleep(2)
                info = json.loads(path.read_text())
                assert info["tests"] == ["nuevo"] and info["code"] == sha(prev.HERE / "reposo69.py")
                values.extend(pool.map(teacher, [(old, name, i) for i in ids]))
                print(name, old, len(values), flush=True)
            assert set(values[0]) == set(SHAPE)
            n = 6 * len(values)
            for k, shape in SHAPE.items():
                x = np.concatenate([v[k] for v in values])
                assert x.shape == (n, *shape) and x.dtype == "float32" and np.isfinite(x).all()
                data[name + "_" + k] = x
            stats[name] = dict(
                hands=len(values), films=n, visible=int(data[name + "_label"][:, 0].sum())
            )
            print(stats[name], flush=True)
    path = ROOT / "banco70.npz"
    np.savez_compressed(path, **data)
    save(ROOT / "entrada.json", dict(sha256=sha(path), bytes=path.stat().st_size, parts=stats))


def verify():
    from shutil import copyfile

    import torch

    from red70 import Net

    folder = ROOT / "gpu"
    out = HERE / "pesos"
    out.mkdir(exist_ok=True)
    cards = []
    for i in range(3):
        p = folder / f"color{i}.npz"
        card = json.loads(p.with_suffix(".json").read_text())
        assert card["index"] == i and card["sha256"] == sha(p) and "RTX PRO 6000" in card["gpu"]
        assert card["program"] == sha(HERE / "entrenar70.py") and card["model"] == sha(
            HERE / "red70.py"
        )
        assert (
            card["input"] == sha(ROOT / "banco70.npz")
            and card["steps"] >= 100
            and card["channels"] == 13
        )
        assert card["selected"] == min(card["history"], key=lambda v: v["verification"])["step"]
        m = Net(i)
        with np.load(p, allow_pickle=False) as w:
            m.load_state_dict({k: torch.from_numpy(v) for k, v in w.items()}, strict=True)
        assert all(torch.isfinite(a).all() for a in m.parameters())
        assert sum(a.numel() for a in m.parameters()) == card["parameters"]
        copyfile(p, out / p.name)
        cards.append(card)
        print(i, card["steps"], card["selected"], card["seconds"])
    save(HERE / "Entrenamiento.json", cards)


if __name__ == "__main__":
    import sys

    if "--verificar" in sys.argv:
        verify()
    else:
        pack()
