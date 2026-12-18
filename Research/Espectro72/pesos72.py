"""Verificar las nueve ejecuciones y conservar el mejor paso de verificación de cada una."""

import json

import numpy as np
from capas66 import save, sha

from banco72 import HERE, ROOT
from red72 import columns


def verify():
    from shutil import copyfile

    import torch

    from red72 import Net

    folder = ROOT / "gpu"
    out = HERE / "pesos"
    out.mkdir(exist_ok=True)
    cards = []
    for i in range(9):
        p = folder / f"color{i}.npz"
        card = json.loads(p.with_suffix(".json").read_text())
        assert (
            card["index"] == i
            and card["sha256"] == sha(p)
            and ("RTX PRO 6000" if i < 3 else "L4") in card["gpu"]
        )
        assert card["program"] == sha(HERE / "entrenar72.py") and card["model"] == sha(HERE / "red72.py")
        assert (
            card["input"] == sha(ROOT / "banco72.npz")
            and card["steps"] >= 100
            and card["channels"] == 13
        )
        assert card["selected"] == min(card["history"], key=lambda v: v["verification"])["step"]
        m = Net(i)
        assert card["columns"] == columns(i % 3) and card["end"] > card["begin"]
        with np.load(p, allow_pickle=False) as w:
            m.load_state_dict({k: torch.from_numpy(v) for k, v in w.items()}, strict=True)
        assert all(torch.isfinite(a).all() for a in m.parameters())
        assert sum(a.numel() for a in m.parameters()) == card["parameters"]
        copyfile(p, out / p.name)
        cards.append(card)
        print(i, card["steps"], card["selected"], card["seconds"])
    save(HERE / "Entrenamiento.json", cards)


if __name__ == "__main__":
    verify()
