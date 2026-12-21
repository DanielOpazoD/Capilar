"""Audita los pesos y reproduce la pérdida de verificación en CPU sin servicios externos."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from train174 import Net, loss
from entrenar174 import assign


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def network(i, card, params):
    require(sha(params) == card["sha256"], "Pesos modificados")
    net = Net(i).eval()
    require(sum(p.numel() for p in net.parameters()) == card["parameters"], "Tamaño")
    with np.load(params, allow_pickle=False) as z:
        state = {k: torch.from_numpy(z[k]) for k in z.files}
        require(
            len(state) == len(z.files) == len(net.state_dict()), "Cantidad de tensores"
        )
    for k, ref in net.state_dict().items():
        tensor = state[k]
        require(ref.dtype == tensor.dtype and ref.shape == tensor.shape, k)
        require(torch.isfinite(tensor).all().item(), k)
    for k, ref in net.named_buffers():
        require(torch.equal(ref, state[k]), k)
    net.load_state_dict(state, strict=True)
    return net


def probe(net, x):
    """Una intervención por perfil y 37 instantes posibles de corte."""
    n, t, _ = x.shape
    cut = torch.arange(n) % (t - 1) + 1
    prefix = torch.arange(t)[None, :] < cut[:, None]
    changed = torch.where(prefix[:, :, None], x, x.roll(137, 0))
    require(
        torch.all((x[:, :, 178:] != changed[:, :, 178:]).flatten(1).any(1)).item(),
        "Colas idénticas",
    )
    a, b = net(x), net(changed)
    for z in (a, b):
        require(
            all(torch.isfinite(out).all().item() for out in z), "Salidas no finitas"
        )
        p = z[0].softmax(2)
        require(
            p.shape == (n, 38, 39)
            and torch.allclose(p.sum(2), torch.ones_like(p[:, :, 0])),
            "Distribución",
        )
    before = max((u[prefix] - v[prefix]).abs().max().item() for u, v in zip(a, b))
    after = (a[0][:, -1] - b[0][:, -1]).abs().amax(1)
    require(
        before <= 1e-10 if x.dtype == torch.float64 else before <= 1e-4,
        "Cambio del pasado",
    )
    require((after > 1e-6).any().item(), "Insensibilidad a la imagen")
    return dict(n=n, maxChangeBeforeCut=before, changedAtEnd=int((after > 1e-6).sum()))


def verify(bank=None):
    torch.set_num_threads(2)
    docs = read(HERE / "Entrenamiento.json")
    expected = read(HERE / "matrices.json")
    sources = {
        "program": sha(HERE / "entrenar174.py"),
        "model": sha(HERE.parent / "train174.py"),
        "input": expected["input"],
    }
    require(len(docs) == 8, "Número de modelos")
    if bank:
        require(sha(bank) == sources["input"], "Banco")
        with np.load(bank, allow_pickle=False) as data:
            x, y = [torch.from_numpy(data["verifica_" + k]) for k in ["x", "label"]]
        require(x.shape == (480, 38, 244) and y.shape == (480, 1526), "Dimensiones")
    checks = []
    with torch.inference_mode():
        for i, card in enumerate(docs):
            require(
                card["index"] == i
                and card["family"] == i // 2
                and i in assign(card["group"], card["worker"]),
                "Distribución",
            )
            require(
                "L4" in card["gpu"]
                and card["train"] == 6968
                and card["validation"] == 480,
                "Origen",
            )
            require(all(card[k] == v for k, v in sources.items()), "Huellas")
            require(card["batch"] == 96 and 100 <= card["steps"] <= 2700, "Pasos")
            require(card["history"][-1]["step"] == card["steps"], "Historial")
            best = min(card["history"], key=lambda z: z["verification"])
            require(card["selected"] == best["step"], "Selección")
            net = network(i, card, HERE / "pesos" / f"{i}.npz")
            row = dict(index=i, step=card["selected"], gpu=best["verification"])
            if bank:
                cpu = loss(net, x, y).item()
                error = abs(cpu - row["gpu"])
                require(
                    math.isfinite(cpu) and error <= 1e-4 * (1 + abs(row["gpu"])),
                    "Pérdida",
                )
                indices = torch.arange(74) * 113 % len(x)
                row.update(
                    cpu=cpu,
                    delta=error,
                    single=probe(net, x),
                    double=probe(net.double(), x[indices].double()),
                )
            checks.append(row)
    return dict(torch=str(torch.__version__), numpy=str(np.__version__), results=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--banco", type=Path)
    print(
        json.dumps(
            verify(parser.parse_args().banco),
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
    )
