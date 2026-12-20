import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import torch

from red82 import Net

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r82"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy():
    (HERE / "pesos").mkdir(exist_ok=True)
    cards = []
    src = HOME / "gpu"
    for i in range(12):
        p = src / f"color{i}.npz"
        c = json.loads(p.with_suffix(".json").read_text())
        assert c["input"] == sha(HOME / "banco82.npz") and c["sha256"] == sha(p)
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
            or c["model"] != sha(HERE / "red82.py")
            or c["program"] != sha(HERE / "entrenar82.py")
        ):
            raise ValueError("Pesos o código distintos de la ejecución congelada")
        net = Net(i)
        with np.load(p) as d:
            net.load_state_dict({k: torch.from_numpy(v) for k, v in d.items()})
        models.append(net.eval().to(device))
    return models


def device():
    return "mps" if torch.backends.mps.is_available() else "cpu"


@torch.inference_mode()
def predict(nets, x, end=9.75):
    d = next(nets[0].parameters()).device
    batches = []
    cutoff = np.broadcast_to(end, (len(x),)).astype("f")
    for i in range(0, len(x), 96):
        u = torch.as_tensor(x[i : i + 96], dtype=torch.float32, device=d)
        t = torch.as_tensor(cutoff[i : i + 96], device=d)
        outputs = []
        for net in nets:
            logits, gate, phase = net(u, t)
            outputs.append(
                torch.cat([logits.softmax(1), gate[:, None], phase.sigmoid()], 1)
            )
        batches.append(torch.stack(outputs, 1).cpu().numpy())
    v = np.concatenate(batches).astype("f")
    assert v.shape == (len(x), 12, 77) and np.isfinite(v).all()
    assert np.allclose(v[:, :, :38].sum(-1), 1, atol=2e-5)
    return v


def check(models):
    with np.load(HOME / "banco82.npz") as f:
        x = f["verifica_x"][:20].astype("f")
    report = {}
    for stop in (3.0, 4.75, 7.5, 9.5):
        k = int((stop - 0.5) * 4) + 1
        y = x.copy()
        y[:, 1 + k :] = 255 - y[:, 1 + k :]
        a, b = predict(models, x, stop), predict(models, y, stop)
        gap = float(abs(a - b).max())
        assert gap < 1.0e-5 and a[:, :, k:38].max() < 1.0e-7
        report[stop] = gap
    return report


if __name__ == "__main__":
    torch.set_num_threads(2)
    copy()
    result = check(load())
    (HERE / "Mascara.json").write_text(json.dumps(result, indent=1))
    print(result)
