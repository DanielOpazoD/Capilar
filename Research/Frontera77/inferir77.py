import sys
import json
import hashlib
import shutil
import numpy as np
import torch
from red77 import Net
from rasgos77 import HOME, HERE
from modelo77 import PAST


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy():
    (HERE / "pesos").mkdir(exist_ok=True)
    cards = []
    src = HOME / "gpu"
    for i in range(27):
        p = src / f"color{i}.npz"
        c = json.loads(p.with_suffix(".json").read_text())
        assert c["input"] == sha(HOME.parent / "r76" / "banco74.npz") and c[
            "sha256"
        ] == sha(p)
        assert c["index"] == i and c["steps"] >= 100
        shutil.copy(p, HERE / "pesos" / p.name)
        cards.append(c)
    (HERE / "Entrenamiento.json").write_text(json.dumps(cards, indent=1))


def load(device="cpu"):
    models = []
    cards = json.loads((HERE / "Entrenamiento.json").read_text())
    assert len(cards) == 27
    for i, c in enumerate(cards):
        p = HERE / "pesos" / f"color{i}.npz"
        if (
            c["index"] != i
            or sha(p) != c["sha256"]
            or c["model"] != sha(HERE / "red77.py")
            or c["program"] != sha(HERE / "entrenar77.py")
        ):
            raise ValueError("Pesos o código distintos de la ejecución congelada")
        net = Net(i)
        with np.load(p) as d:
            net.load_state_dict({k: torch.from_numpy(v) for k, v in d.items()})
        models.append(net.eval().to(device))
    return models


@torch.inference_mode()
def predict(models, x):
    device = next(models[0].parameters()).device
    out = []
    for i in range(0, len(x), 256):
        u = torch.as_tensor(x[i : i + 256], device=device, dtype=torch.float32)
        out.append(torch.stack([m(u)[0].exp() for m in models], 1).cpu().numpy())
    p = np.concatenate(out)
    assert np.isfinite(p).all() and np.allclose(p.sum(2), 1, atol=2e-5)
    return p


if __name__ == "__main__":
    torch.set_num_threads(3)
    if len(sys.argv) == 1:
        copy()
    models = load("mps" if torch.backends.mps.is_available() else "cpu")
    for g in sys.argv[1:] or PAST:
        x = np.load(HOME / "datos" / (g + ".npy"))
        y = predict(models, x)
        np.savez(HOME / "datos" / (g + ".npz"), p=y)
        print(g, len(y), flush=True)
