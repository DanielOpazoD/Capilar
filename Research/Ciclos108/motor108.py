"""Inferencia compartida. El lector recibe solo perfiles y decisiones del video."""

from functools import lru_cache
from importlib import import_module
import numpy as np
import torch
from datos import sha, read, write


from campo108 import ROOT, CACHE, profiles, LAST
import motor


def dataset(k):
    rr, x, v, old = profiles(k)
    if isinstance(k, int) and 96 <= k <= 107:
        prior = read(
            ROOT.parent
            / ("Ciclos96" if k < 102 else "Ciclos102")
            / f"r{k}/Lecturas.json"
        )
        assert [r["key"] for r in prior] == [r["key"] for r in rr]
        for r, q in zip(rr, prior):
            r["anchor"] = q["anchor"]
    else:
        u = motor.observations(rr, old, v, old)
        ref, _ = motor.run(85, u)
        for r in rr:
            r["anchor"] = ref[r["idx"]] if r["idx"] is not None else r["origin"]
    return rr, motor.observations(rr, x, v, old)


def development():
    rows = []
    xx = []
    vv = []
    legacy = []
    for k in range(96, 108):
        rr, a = dataset(k)
        for r in rr:
            if r["idx"] is not None:
                r["idx"] = len(rows)
                rows.append(r)
        xx.append(a.x)
        vv.append(a.v)
        legacy.append(a.rgb)
    return rows, motor.observations(
        rows, np.concatenate(xx), np.concatenate(vv), np.concatenate(legacy)
    )


def inference(module, nets, a):
    return predict(nets, module.inputs(a) if hasattr(module, "inputs") else a.x)


def folder(k):
    return ROOT / f"r{k}"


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
        "campo108.py",
        "evidencia108.py",
        "motor108.py",
        "ciclo108.py",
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
    if k == 85:
        return a.anchor, ["85"] * len(a.x)
    nets, p, module = fixed(k)
    prev, _ = run(p["previous"], a)
    return module.apply(a, prev, inference(module, nets, a), p)
