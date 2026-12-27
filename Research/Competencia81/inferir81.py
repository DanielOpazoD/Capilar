import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import torch

from red81 import Net

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1] / "build" / "r81"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy():
    (HERE / "pesos").mkdir(exist_ok=True)
    cards = []
    src = HOME / "gpu"
    for i in range(12):
        p = src / f"color{i}.npz"
        c = json.loads(p.with_suffix(".json").read_text())
        assert c["input"] == sha(HOME / "banco81.npz") and c["sha256"] == sha(p)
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
            or c["model"] != sha(HERE / "red81.py")
            or c["program"] != sha(HERE / "entrenar81.py")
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
    """Only completed comparisons. Entries before the first forecast are zero and masked in analysis."""
    d = next(nets[0].parameters()).device
    probs = []
    differences = []
    for i in range(0, len(x), 96):
        u = torch.as_tensor(x[i : i + 96], dtype=torch.float32, device=d)
        cutoff = torch.full((len(u),), float(end), device=d)
        mask = nets[0].grid <= end
        ps = []
        es = []
        for net in nets:
            scores, logit, _, err, _ = net(u, cutoff)
            ps.append(
                torch.cat(
                    [
                        scores.softmax(-1) * logit[:, None].sigmoid(),
                        (-logit[:, None]).sigmoid(),
                    ],
                    1,
                )
            )
            es.append(torch.where(mask[None, :, None, None], err, 0.0))
        probs.append(torch.stack(ps, 1).cpu().numpy())
        differences.append(torch.stack(es, 1).cpu().numpy())
    p, e = np.concatenate(probs), np.concatenate(differences)
    assert (
        np.isfinite(e).all()
        and np.isfinite(p).all()
        and np.allclose(p.sum(2), 1, atol=2e-5)
    )
    return p, e


def check(models):
    x = np.load(HOME / "banco81.npz")["verifica_x"][:12].astype("f")
    d = next(models[0].parameters()).device
    grid = 0.5 + 0.25 * np.arange(38)
    result = {}
    for stop in [2.0, 4.75, 7.5, 9.5]:
        y = x.copy()
        y[:, 1:][:, grid > stop] = 255 - y[:, 1:][:, grid > stop]
        a, e = predict(models, x, stop)
        b, f = predict(models, y, stop)
        delta = float(abs(a - b).max())
        error = float(abs(e - f).max())
        limit = int((grid <= stop).sum())
        with torch.inference_mode():
            forecast = max(
                float(
                    (
                        net(torch.tensor(x, device=d))[-1][:, :limit]
                        - net(torch.tensor(y, device=d))[-1][:, :limit]
                    )
                    .abs()
                    .max()
                )
                for net in models
            )
        assert max(delta, error, forecast) < 1e-5 and a[:, :, limit:38].max() < 1e-7
        result[stop] = dict(probability=delta, error=error, forecast=forecast)
    return result


if __name__ == "__main__":
    torch.set_num_threads(3)
    copy()
    result = check(load(device()))
    (HERE / "Mascara.json").write_text(json.dumps(result, indent=1))
    print(result)
