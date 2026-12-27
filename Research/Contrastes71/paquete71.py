"""Profesor óptico con signo, separado de la entrada sensorial. Sin vídeos identificables."""

import json
import time
from concurrent.futures import ProcessPoolExecutor

import banco70
import numpy as np
from banco63 import pool_init
from banco67 import material
from banco68 import atlas
from capas66 import save, sha
from reposo69 import GRID

from banco71 import HERE, ROOT, SETS, TRAIN, fields, series

SHAPE = {"x": (38, 13, 24), "label": (5,), "truth": (38, 28)}
COUNTS = {"entrena": 4032, "verifica": 672}


def sensors(native, clean, vis):
    # La cuantización se reproduce también al leer una película individual.
    return np.concatenate([native, clean[..., 1:2], clean[..., 3:5], vis[..., None]], -1).astype(
        np.float16
    )


def teacher(pair):
    name, seed = pair
    old = name.startswith("70-")
    sim = banco70 if old else None
    folder = ROOT / "puntos" / name
    home = (sim.ROOT if old else ROOT) / name.removeprefix("70-")
    obs = folder / f"{seed}.json"
    for _ in range(1800):
        if obs.is_file() and obs.stat().st_size > 20:
            break
        time.sleep(1.0)
    data = json.loads(obs.read_text())
    src = json.loads((home / obs.name).read_text())
    cases = sim.series(home.name, seed) if old else series(name, seed)
    t = np.arange(-1, 301) / 30.0
    out = []
    for (r, h, _, _), row, o in zip(cases, src, data, strict=True):
        assert (
            r["key"] == row["key"] == o["key"]
            and r["goal"] == row["T"]
            and r["case"] == row["case"]
            and r["wave"]
        )
        if not out:
            base, coef = atlas(h, r)
            weights = material(h, r)[1]

            def enc(v):
                return 255 * np.clip(v * r["atten69"], 0.0, 1.0) ** (1.0 / 2.2)

            maxval = base + sum(coef[i].sum(1) * r["amp"] ** (i + 1) for i in range(3))
            amplitude = (enc(maxval) - enc(base))[:, 1].mean()
        y, _, _, d, _ = (sim.fields if old else fields)(h, r, t)
        valid = o["nuevo"] == "ok"
        shift = o["start"] - row["start"] if valid else 0.0
        ix = np.rint(30 * (GRID[14:] + shift)).astype(int) + 1
        ix = ix.clip(0, len(t) - 1)
        u = y[ix] * r["amp"]
        val = base + sum(np.einsum("ijc,tj->tic", coef[i], u ** (i + 1)) for i in range(3))
        g = (enc(val) - enc(base))[:, :, 1]
        target = np.column_stack([y[ix] @ weights.T, d[ix], g, g.mean(1)])
        out.append(
            ([valid, row["T"] is not None, r["virtual"] - shift, r["case"] != "nulo", amplitude], target)
        )
    label, truth = (np.asarray(v, dtype="f") for v in zip(*out, strict=True))
    return dict(label=label, truth=truth)


def labels(name):
    if name.startswith("70-"):
        ids = banco70.SETS[name[3:]]
    else:
        ids = SETS[name]
    path = ROOT / (name + "-objetivo.npz")
    if not path.exists():
        with ProcessPoolExecutor(4, initializer=pool_init) as pool:
            items = list(pool.map(teacher, [(name, s) for s in ids]))
        np.savez(path, **{k: np.concatenate([r[k] for r in items]) for k in items[0]}, ids=list(ids))
    with np.load(path, allow_pickle=False) as f:
        assert np.array_equal(f["ids"], list(ids))
        y = {k: f[k] for k in ("label", "truth")}
    if name not in ("entrena", "verifica", "70-entrena", "70-verifica"):
        return y
    series = []
    folder = ROOT / "puntos" / name
    for seed in ids:
        with np.load(folder / f"{seed}.npz", allow_pickle=False) as z:
            series.append(sensors(z["native"][:, 0], z["clean"][:, 0], z["vis"][:, 0]))
    return dict(**y, x=np.concatenate(series))


def pack():
    train = {}
    seen = set()
    stats = {}
    values = {}
    for name in (*TRAIN, *("70-" + k for k in TRAIN)):
        ids = banco70.SETS[name[3:]] if name.startswith("70-") else SETS[name]
        assert seen.isdisjoint(ids)
        seen.update(ids)
        values[name] = labels(name)
        print(name, len(values[name]["x"]), flush=True)
    for k, n in COUNTS.items():
        for key, dim in SHAPE.items():
            a = np.concatenate([values[k][key], values["70-" + k][key]])
            assert (
                a.shape == (n, *dim)
                and a.dtype == ("float16" if key == "x" else "float32")
                and np.isfinite(a).all()
            )
            train[k + "_" + key] = a
        lab = train[k + "_label"]
        assert np.array_equal(lab[:, 1], np.tile([1.0, 0.0, 1.0, 0.0, 0.0, 0.0], n // 6))
        stats[k] = dict(hands=n // 6, films=n, visible=int(lab[:, 0].sum()))
    p = ROOT / "banco71.npz"
    np.savez_compressed(p, **train)
    save(ROOT / "entrada.json", dict(sha256=sha(p), bytes=p.stat().st_size, parts=stats))
    print(stats)


def verify():
    from shutil import copyfile

    import torch

    from red71 import Net

    folder = ROOT / "gpu"
    out = HERE / "pesos"
    out.mkdir(exist_ok=True)
    cards = []
    for i in range(3):
        p = folder / f"color{i}.npz"
        card = json.loads(p.with_suffix(".json").read_text())
        assert card["index"] == i and card["sha256"] == sha(p) and "RTX PRO 6000" in card["gpu"]
        assert card["program"] == sha(HERE / "entrenar71.py") and card["model"] == sha(HERE / "red71.py")
        assert (
            card["input"] == sha(ROOT / "banco71.npz")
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
