import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import torch

from red83 import Net

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r83"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy():
    (HERE / "pesos").mkdir(exist_ok=True)
    cards = []
    src = HOME / "gpu"
    for i in range(12):
        p = src / f"color{i}.npz"
        c = json.loads(p.with_suffix(".json").read_text())
        assert c["input"] == sha(HOME / "banco83.npz") and c["sha256"] == sha(p)
        assert c["index"] == i and c["steps"] >= 100
        shutil.copy(p, HERE / "pesos" / p.name)
        cards.append(c)
    (HERE / "Entrenamiento.json").write_text(json.dumps(cards, indent=1))


def load(device="cpu"):
    models = []
    cards = json.loads((HERE / "Entrenamiento.json").read_text())
    assert len(cards) == 12
    for i, c in enumerate(cards):
        p = HERE / "pesos" / f"color{i}.npz"
        if (
            c["index"] != i
            or sha(p) != c["sha256"]
            or c["model"] != sha(HERE / "red83.py")
            or c["program"] != sha(HERE / "entrenar83.py")
        ):
            raise ValueError("Pesos o código distintos de la ejecución congelada")
        net = Net(i)
        with np.load(p) as d:
            net.load_state_dict({k: torch.from_numpy(v) for k, v in d.items()})
        models.append(net.eval().to(device))
    return models


@torch.inference_mode()
def predict(nets, x, optics=False):
    results = []
    light = []
    for i in range(0, len(x), 96):
        u = torch.as_tensor(
            x[i : i + 96], dtype=torch.float32, device=next(nets[0].parameters()).device
        )
        batches = []
        layers = []
        for net in nets:
            out, rest, scale, artifact = net(u)
            batches.append(out)
            if optics and net.optical:
                layers.append(torch.cat((rest, scale, artifact), -1))
        results.append(torch.stack(batches, 1).cpu().numpy())
        if optics:
            light.append(torch.stack(layers).mean(0).cpu().numpy())
    z = np.concatenate(results)
    assert z.shape == (len(x), 12, 38, 9) and np.isfinite(z).all()
    return (z, np.concatenate(light)) if optics else z


@torch.inference_mode()
def check(nets):
    with np.load(HOME / "banco83.npz") as f:
        x = torch.from_numpy(f["verifica_x"][-20:]).float()
    gaps = {}
    for k in (1, 4, 11, 18, 25, 32, 37):
        y = x.clone()
        y[:, 1 + k :] = 255 - x[:, 1 + k :]
        gap = max(
            float((a[:, :k] - b[:, :k]).abs().max())
            for m in nets
            for a, b in zip(m(x), m(y))
        )
        assert gap <= 1e-6
        gaps[str(0.375 + 0.25 * k)] = gap
    return gaps


if __name__ == "__main__":
    torch.set_num_threads(3)
    copy()
    nets = load()
    data = check(nets)
    (HERE / "Mascara.json").write_text(json.dumps(data, indent=1))
    print(data, flush=True)
    with np.load(HOME / "dev.npz") as f:
        np.save(HOME / "salida.npy", predict(nets, f["x"]))
