import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import torch

from red80 import Net

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r80"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy():
    (HERE / "pesos").mkdir(exist_ok=True)
    cards = []
    src = HOME / "gpu"
    for i in range(18):
        p = src / f"color{i}.npz"
        c = json.loads(p.with_suffix(".json").read_text())
        assert c["input"] == sha(HOME / "banco80.npz") and c["sha256"] == sha(p)
        assert c["index"] == i and c["steps"] >= 100
        shutil.copy(p, HERE / "pesos" / p.name)
        cards.append(c)
    (HERE / "Entrenamiento.json").write_text(json.dumps(cards, indent=1))


def load(device="cpu"):
    models = []
    cards = json.loads((HERE / "Entrenamiento.json").read_text())
    assert len(cards) == 18
    for i, c in enumerate(cards):
        p = HERE / "pesos" / f"color{i}.npz"
        if (
            c["index"] != i
            or sha(p) != c["sha256"]
            or c["model"] != sha(HERE / "red80.py")
            or c["program"] != sha(HERE / "entrenar80.py")
        ):
            raise ValueError("Pesos o código distintos de la ejecución congelada")
        net = Net(i)
        with np.load(p) as d:
            net.load_state_dict({k: torch.from_numpy(v) for k, v in d.items()})
        models.append(net.eval().to(device))
    return models


def joint(outputs):
    scores, gate, _ = outputs
    return torch.cat(
        [scores.softmax(1) * gate[:, None].sigmoid(), (-gate[:, None]).sigmoid()], 1
    )


@torch.inference_mode()
def predict(models, x, end=9.75):
    device = next(models[0].parameters()).device
    out = []
    for i in range(0, len(x), 96):
        u = torch.as_tensor(x[i : i + 96], device=device, dtype=torch.float32)
        out.append(
            torch.stack(
                [
                    joint(m(u, torch.full((len(u),), float(end), device=device)))
                    for m in models
                ],
                1,
            )
            .cpu()
            .numpy()
        )
    p = np.concatenate(out)
    assert np.isfinite(p).all() and np.allclose(p.sum(2), 1, atol=2e-5)
    return p


def device():
    return "mps" if torch.backends.mps.is_available() else "cpu"


def check(models):
    x = np.load(HOME / "banco80.npz")["verifica_x"][:18].astype("f")
    rng = np.random.default_rng(781)
    result = {}
    for end in [3.0, 5.0, 7.0, 9.75]:
        grid = 0.5 + 0.25 * np.arange(38)
        y = x.copy()
        y[:, 1:][:, grid > end] = rng.normal(size=y[:, 1:][:, grid > end].shape) * 100
        p = predict(models, x, end)
        alt = predict(models, y, end)
        change = float(np.abs(p - alt).max())
        assert change < 1.0e-6
        assert p[:, :, :38][:, :, grid > end].sum() < 1.0e-6
        result[end] = change
    return result


if __name__ == "__main__":
    torch.set_num_threads(2)
    copy()
    models = load(device())
    result = check(models)
    (HERE / "Mascara.json").write_text(json.dumps(result, indent=1))
    print(result)
