"""Exportación positiva por esquema. Solo observaciones de entrenamiento y selección simuladas."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from banco63 import pool_init
from banco67 import material, signals
from banco68 import design
from capas66 import save, sha

from banco69 import HERE, ROOT, SETS
from reposo69 import GRID

SHAPE = {
    "rgb": (38, 40, 3),
    "ref": (40, 3),
    "clean": (38, 13, 6),
    "vis": (38, 13),
    "label": (4,),
    "truth": (38, 14),
}


def teacher(pair):
    name, seed = pair
    folder = ROOT / "puntos" / name
    src = json.loads((ROOT / name / f"{seed}.json").read_text())
    obs = json.loads((folder / f"{seed}.json").read_text())
    out = []
    for j, (cfg, h, _, (kind, law, z, _), _) in enumerate(design("entrena", seed)):
        if j >= 6:
            break
        r, o = src[j], obs[j]
        assert r["key"] == o["key"] and r["case"] == kind and r["law"] == law and r["seed"] == seed
        valid = float(o["nuevo"] == "ok")
        shift = o.get("start", r["start"]) - r["start"]
        if not valid:
            shift = 0.0
        data = dict(
            cfg, case=kind, law61=law, virtual=z, goal=r["T"], limit61=0.105, fps=30, start=r["start"]
        )
        if j == 0:
            weights = material(h, data)[1]
        t = np.arange(-1, 302) / 30.0
        y, _, _, d, _ = signals(h, data, t)
        target = np.column_stack((y @ weights.T, d))
        ix = np.rint(30 * (GRID[14:] + shift)).astype(int) + 1
        # Ninguna etiqueta se usa en el modelo de entrada.
        label = [valid, float(r["T"] is not None), z - shift, float(kind != "nulo")]
        out.append((label, target[ix.clip(0, len(t) - 1)]))
    with np.load(folder / f"{seed}.npz", allow_pickle=False) as f:
        bank = {k: v[:, 0] for k, v in f.items()}
    bank["label"], bank["truth"] = (np.array(v, dtype="f") for v in zip(*out, strict=True))
    return bank


def pack():
    data = {}
    stats = {}
    with ProcessPoolExecutor(7, initializer=pool_init) as pool:
        for name in ("entrena", "verifica"):
            info = json.loads((ROOT / f"puntos/{name}/index.json").read_text())
            assert info["tests"] == ["nuevo"] and info["code"] == sha(HERE / "reposo69.py")
            values = list(pool.map(teacher, [(name, seed) for seed in SETS[name]]))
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
    path = ROOT / "banco69.npz"
    np.savez_compressed(path, **data)
    save(ROOT / "entrada.json", dict(sha256=sha(path), bytes=path.stat().st_size, parts=stats))


def verify():
    from shutil import copyfile

    import torch
    from red69 import Net

    folder = ROOT / "gpu"
    out = HERE / "pesos"
    out.mkdir(exist_ok=True)
    cards = []
    for i in range(3):
        p = folder / f"color{i}.npz"
        card = json.loads(p.with_suffix(".json").read_text())
        assert card["index"] == i and card["sha256"] == sha(p) and "RTX PRO 6000" in card["gpu"]
        assert card["program"] == sha(HERE / "entrenar69.py") and card["model"] == sha(
            HERE / "red69.py"
        )
        assert (
            card["input"] == sha(ROOT / "banco69.npz")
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
