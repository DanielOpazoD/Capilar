"""Inferencia compartida. El lector recibe solo perfiles y decisiones del video."""

from dataclasses import dataclass
from functools import lru_cache
from importlib import import_module
import json
import numpy as np
import torch
from datos import ROOT, CACHE, sha, read, write


@dataclass
class Input:
    x: np.ndarray
    v: np.ndarray
    rgb: np.ndarray
    start: np.ndarray
    origin: list
    anchor: list

    def subset(self, mask):
        return Input(
            self.x[mask],
            self.v[mask],
            self.rgb[mask],
            self.start[mask],
            *[
                [a for a, b in zip(seq, mask) if b]
                for seq in [self.origin, self.anchor]
            ],
        )


def folder(k):
    return ROOT / f"r{k}"


def observations(rr, x, v, rgb):
    rows = [r for r in rr if r["idx"] is not None]
    assert len(rows) == len(x) == len(v) == len(rgb)
    assert all(r["idx"] == i for i, r in enumerate(rows))
    return Input(
        x,
        v,
        rgb,
        np.array([r["onset"] for r in rows]),
        [r["origin"] for r in rows],
        [r["anchor"] for r in rows],
    )


def loadnets(k):
    root = folder(k)
    module = import_module(f"r{k}.red{k}")
    nets = []
    for i, card in enumerate(read(root / "Entrenamiento.json")):
        path = root / f"pesos/color{i}.npz"
        assert sha(path) == card["sha256"] and card["index"] == i
        assert (
            sha(root / f"red{k}.py") == card["model"]
            and sha(root / f"entrenar{k}.py") == card["program"]
        )
        m = module.Net(i)
        with np.load(path) as f:
            m.load_state_dict({a: torch.tensor(b) for a, b in f.items()})
        nets.append(m.eval())
    assert len(nets) == 12
    return nets


def install(k):
    import shutil

    where = CACHE / str(k) / "gpu"
    root = folder(k)
    (root / "pesos").mkdir(exist_ok=True)
    cards = []
    for i in range(12):
        c = read(where / f"color{i}.json")
        assert c["input"] == read(root / "Banco.json")["sha"]
        assert c["steps"] >= 100
        shutil.copyfile(where / f"color{i}.npz", root / f"pesos/color{i}.npz")
        cards.append(c)
    write(root / "Entrenamiento.json", cards)


@torch.inference_mode()
def predict(nets, x):
    outputs = []
    for m in nets:
        rows = [
            m(torch.tensor(x[i : i + 128], dtype=torch.float32))
            for i in range(0, len(x), 128)
        ]
        outputs.append([torch.cat(z).numpy() for z in zip(*rows)])
    values = [np.stack(q, axis=1) for q in zip(*outputs)]
    assert all(np.isfinite(q).all() for q in values)
    return values


def stamp(k):
    root = folder(k)
    names = [
        "datos.py",
        "motor.py",
        "banco.py",
        "ciclo.py",
        "auditoria/medir.py",
        "Protocolo.md",
    ]
    paths = [ROOT / a for a in names] + [
        root / a
        for a in (
            "Hipotesis.md",
            "Banco.json",
            "Entrenamiento.json",
            f"red{k}.py",
            f"entrenar{k}.py",
            "regla.py",
            "Politica.json",
        )
    ]
    paths += sorted((root / "pesos").glob("*.npz")) + sorted(root.glob("*.npz"))
    return {str(p.relative_to(ROOT)): sha(p) for p in paths}


def verify(k):
    from sellar83 import verify as prior

    prior()
    if stamp(k) != read(folder(k) / "Sello.json"):
        raise ValueError(f"Sello {k} alterado")


@lru_cache
def fixed(k):
    verify(k)
    return loadnets(k), read(folder(k) / "Politica.json"), import_module(f"r{k}.regla")


def run(k, a):
    if k == 82:
        return a.origin, ["82B"] * len(a.x)
    nets, p, module = fixed(k)
    prev, _ = run(p["previous"], a)
    return module.apply(a, prev, predict(nets, a.x), p)
