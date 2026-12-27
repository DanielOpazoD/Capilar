"""Verificación numérica local de los pesos de Capilar 170. Imprime JSON."""

import argparse
import hashlib
import json
from math import isfinite
from pathlib import Path
import sys

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "r170"
ABS = 1e-4
REL = 1e-4


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def prefix_probe(net, x):
    """Un corte por perfil. Intercambiar el futuro conserva el prefijo exacto."""
    n, steps, _ = x.shape
    cut = torch.arange(n) % (steps - 1) + 1
    prefix = torch.arange(steps)[None, :] < cut[:, None]
    other = torch.where(prefix[:, :, None], x, x.roll(137, dims=0))
    check(((other != x).flatten(1).any(1)).all().item(), "Cola sin modificar")

    def passes(signal):
        forward = net(signal)
        features = forward[-1]
        confirm = net.confirm(features)
        project = net.project(forward[0], features)
        retrospective = net.retrospective(features)[0]
        return (*forward, confirm, *project), retrospective

    original, late = passes(x)
    changed, late_alt = passes(other)
    differences = [
        (a[prefix] - b[prefix]).abs().max().item()
        for a, b in zip(original, changed)
    ]
    check(all(isfinite(d) for d in differences), "Prefijo no finito")
    response = (late - late_alt).abs().masked_fill(~prefix, 0).amax(1)
    check(torch.isfinite(response).all().item(), "Retrospectiva no finita")
    return dict(
        profiles=n, cuts=int(cut.max()),
        forwardMaximum=max(differences),
        retrospectiveChanged=(response > 1e-6).sum().item(),
        retrospectiveMaximum=response.max().item(),
    )


def verify(bank, folder, sources):
    check(digest(CODE / "red170.py") == sources["model"], "Código de la red")
    check(digest(CODE / "entrenar170.py") == sources["program"], "Entrenamiento")
    check(digest(bank) == sources["input"], "Banco")
    sys.path.insert(0, str(CODE))
    from red170 import Net, loss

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
                sum(p.numel() for p in net.parameters()) == card["parameters"] == 221730,
                f"{i} número de parámetros",
            )
            with np.load(path, allow_pickle=False) as arrays:
                state = {k: torch.from_numpy(arrays[k]) for k in arrays.files}
                check(len(state) == len(arrays.files) == 119, f"{i} tensores")
            for k, tensor in net.state_dict().items():
                check(state[k].dtype == tensor.dtype, f"{i} tipo de {k}")
                check(torch.isfinite(state[k]).all().item(), f"{i} valores de {k}")
            for key, fixed in net.named_buffers():
                check(
                    torch.allclose(fixed, state[key], rtol=1e-6, atol=1e-7),
                    f"{i} constantes físicas de {key}",
                )
            net.load_state_dict(state, strict=True)
            cpu = loss(net, x, y).item()
            gpu = selected["verification"]
            check(isfinite(cpu) and isfinite(gpu), f"{i} pérdida no finita")
            error = abs(cpu - gpu)
            probe = prefix_probe(net, x)
            # Distinguir dependencia temporal de redondeo de kernels vectorizados.
            indices = (torch.arange(74) * 113) % len(x)
            precise = prefix_probe(net.double(), x[indices].double())
            rows.append(
                dict(index=i, step=card["selected"], sha256=card["sha256"],
                     cpu=cpu, gpu=gpu, delta=error, probe=probe, precise=precise,
                     ok=error <= ABS + REL * abs(gpu))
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
    result = verify(args.banco, args.descarga, read(HERE / "huellas.json")["170"])
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    if not result["verified"]:
        raise SystemExit(1)
