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
from train189 import Net, loss
from entrenar189 import assign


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
    net.load_state_dict(state, strict=True)
    return net


def probe(net, x, dense):
    """Una predicción por video. La inversión temporal es una prueba de sensibilidad."""

    def run(t):
        return torch.cat([net(chunk) for chunk in t.split(160)])

    a = run(x)
    b = run(x.flip(0)).flip(0)
    rev = run(x.flip(1))
    for z in (a, b, rev):
        require(
            z.shape == (len(x), 39) and torch.isfinite(z).all().item(),
            "Dimensión de salida",
        )
    p = a.softmax(-1)
    normalization = float((p.sum(-1) - 1).abs().max())
    permutation = float((p - b.softmax(-1)).abs().max())
    changed = int(((p - rev.softmax(-1)).abs().amax(1) > 1e-6).sum())
    require(
        normalization < 1e-5 and permutation < 1e-4 and changed > 0,
        "Prueba de sensibilidad",
    )
    # Solo los dos últimos modelos disponen de los gradientes.
    altered = x.clone()
    altered[:, :, 66:92] *= -1
    effect = (p - run(altered).softmax(-1)).abs().amax(1)
    detail = int((effect > 1e-6).sum())
    require(
        (dense and detail > 0) or (not dense and effect.max() == 0),
        "Aislamiento del detalle",
    )
    return dict(
        normalization=normalization,
        permutation=permutation,
        changed=changed,
        detail=detail,
        detail_max=float(effect.max()),
    )


def verify(bank=None):
    torch.set_num_threads(2)
    docs = read(HERE / "Entrenamiento.json")
    expected = read(HERE / "matrices.json")
    sources = {
        "program": sha(HERE / "entrenar189.py"),
        "model": sha(HERE.parent / "train189.py"),
        "input": expected["input"],
    }
    require(len(docs) == 8, "Número de modelos")
    if bank:
        require(sha(bank) == sources["input"], "Banco")
        with np.load(bank, allow_pickle=False) as data:
            x, y = [torch.from_numpy(data["verifica_" + k]) for k in ["x", "label"]]
        require(
            x.shape == (expected["v"], 38, 92) and y.shape == (expected["v"], 3),
            "Dimensiones",
        )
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
                and card["train"] == expected["n"]
                and card["validation"] == expected["v"],
                "Origen",
            )
            require(all(card[k] == v for k, v in sources.items()), "Huellas")
            require(card["batch"] == 96 and 100 <= card["steps"] <= 3000, "Pasos")
            require(card["history"][-1]["step"] == card["steps"], "Historial")
            best = min(card["history"], key=lambda z: z["verification"])
            require(card["selected"] == best["step"], "Selección")
            net = network(i, card, HERE / "pesos" / f"{i}.npz")
            row = dict(index=i, step=card["selected"], gpu=best["verification"])
            if bank:
                cpu = sum(
                    loss(net, a, b).item() * len(a)
                    for a, b in zip(x.split(160), y.split(160))
                ) / len(x)
                error = abs(cpu - row["gpu"])
                require(
                    math.isfinite(cpu) and error <= 1e-4 * (1 + abs(row["gpu"])),
                    "Pérdida",
                )
                row.update(
                    cpu=cpu,
                    delta=error,
                    parameters=card["parameters"],
                    **probe(net, x, i >= 6),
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
