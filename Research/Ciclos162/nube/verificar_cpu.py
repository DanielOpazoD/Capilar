"""Verificación numérica local de los pesos de Capilar 164. Imprime JSON."""

import argparse
import hashlib
import json
from math import isfinite
from pathlib import Path
import sys

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "r164"
ABS = 1e-4
REL = 1e-4


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify(bank, folder, sources):
    check(digest(CODE / "red164.py") == sources["model"], "Código de la red")
    check(digest(CODE / "entrenar164.py") == sources["program"], "Entrenamiento")
    check(digest(bank) == sources["input"], "Banco")
    sys.path.insert(0, str(CODE))
    from red164 import Net, loss

    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("highest")
    with np.load(bank, allow_pickle=False) as data:
        x = torch.from_numpy(data["verifica_x"])
        y = torch.from_numpy(data["verifica_label"])
    check(x.shape == (480, 38, 244) and y.shape == (480, 1526), "Partición de verificación")
    cards = (
        [read(folder / f"color{i}.json") for i in range(12)]
        if folder
        else read(CODE / "Entrenamiento.json")
    )
    check(len(cards) == 12, "Número de redes")
    rows = []
    with torch.inference_mode():
        for i, card in enumerate(cards):
            path = (folder or CODE / "pesos") / f"color{i}.npz"
            check(card["index"] == i and digest(path) == card["sha256"], path)
            check(all(card[k] == v for k, v in sources.items()), f"{i} fuentes")
            selected = min(card["history"], key=lambda c: c["verification"])
            check(selected["step"] == card["selected"], f"{i} selección")
            net = Net(i).eval()
            check(
                sum(p.numel() for p in net.parameters()) == card["parameters"] == 129756,
                f"{i} número de parámetros",
            )
            with np.load(path, allow_pickle=False) as arrays:
                state = {k: torch.from_numpy(arrays[k]) for k in arrays.files}
                check(len(state) == len(arrays.files) == 81, f"{i} tensores")
            for k, tensor in net.state_dict().items():
                check(state[k].dtype == tensor.dtype, f"{i} tipo de {k}")
                check(torch.isfinite(state[k]).all().item(), f"{i} valores de {k}")
            net.load_state_dict(state, strict=True)
            cpu = loss(net, x, y).item()
            gpu = selected["verification"]
            check(isfinite(cpu) and isfinite(gpu), f"{i} pérdida no finita")
            error = abs(cpu - gpu)
            rows.append(
                dict(index=i, step=card["selected"], sha256=card["sha256"],
                     cpu=cpu, gpu=gpu, delta=error, ok=error <= ABS + REL * abs(gpu))
            )
    return dict(
        torch=str(torch.__version__),
        numpy=str(np.__version__),
        profiles=len(x),
        sources=sources,
        absoluteTolerance=ABS,
        relativeTolerance=REL,
        maximumDelta=max(r["delta"] for r in rows),
        verified=all(r["ok"] for r in rows),
        rows=rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--banco", required=True, type=Path)
    parser.add_argument("--descarga", type=Path, help="Carpeta con pesos y fichas separados")
    args = parser.parse_args()
    result = verify(args.banco, args.descarga, read(HERE / "huellas.json")["164"])
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    if not result["verified"]:
        raise SystemExit(1)
