"""Instalar y verificar las doce réplicas entrenadas."""

from functools import lru_cache
import shutil
import numpy as np
import torch
from bancos126 import ROOT, CACHE, read, write, sha
from r128.red128 import Net

folder = ROOT / "r128"


def install():
    gpu = CACHE / "128/gpu"
    dest = folder / "pesos"
    dest.mkdir(exist_ok=True)
    cards = []
    for i in range(12):
        name = f"color{i}"
        card = read(gpu / (name + ".json"))
        f = gpu / (name + ".npz")
        assert card["index"] == i and card["sha256"] == sha(f)
        shutil.copyfile(f, dest / f.name)
        cards.append(card)
    write(folder / "Entrenamiento.json", cards)
    load()


@lru_cache
def load():
    cards = read(folder / "Entrenamiento.json")
    assert len(cards) == 12
    nets = []
    for i, card in enumerate(cards):
        f = folder / f"pesos/color{i}.npz"
        assert sha(f) == card["sha256"] and card["index"] == i and card["steps"] >= 100
        assert card["input"] == read(folder / "Banco.json")["sha"]
        assert card["model"] == sha(folder / "red128.py") and card["program"] == sha(
            folder / "entrenar128.py"
        )
        net = Net(i)
        with np.load(f, allow_pickle=False) as data:
            net.load_state_dict({k: torch.tensor(v) for k, v in data.items()})
        nets.append(net.eval())
    return nets


if __name__ == "__main__":
    install()
