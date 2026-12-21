"""Pruebas diagnósticas del conjunto de verificación. No seleccionan el lector."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from comprobar import HERE, network, read, require, sha


def variant(x, kind):
    if kind == "original":
        return x
    # El mismo operador para todas las secuencias. No se consulta el desenlace.
    rev = x.flip(1)
    if kind == "secuencia":
        return rev
    z = x.clone()
    if kind == "detalle":
        cells = z[:, :, :169].unflatten(2, (13, 13))
        cells[..., 4:] = rev[:, :, :169].unflatten(2, (13, 13))[..., 4:]
        z[:, :, 183:] = rev[:, :, 183:]
    elif kind == "referencias":
        z[:, :, 169:183] = rev[:, :, 169:183]
    elif kind == "corona":
        # Rotación de las ocho muestras externas, manteniendo el centro y las cuatro interiores.
        cells = z[:, :, :169].unflatten(2, (13, 13))
        cells[:, :, 5:] = cells[:, :, 5:].roll(3, 2)
    else:
        raise ValueError(kind)
    return z


def score(p, orig, y, hands):
    k = torch.arange(38) * 0.25 + 0.5
    truth = (y[:, :1] > 0) & (k >= y[:, 1:2])
    target = 38 - truth.long().sum(1)
    p = p.double()
    orig = orig.double()

    def sq(a):
        return (a[:, :38].cumsum(1) - truth.double()).square()

    ordered = sq(p)
    diff = (ordered - sq(orig)).mean(1).numpy()
    _, groups = np.unique(hands, return_inverse=True)
    by_hand = np.bincount(groups, weights=diff) / np.bincount(groups)
    return dict(
        rps=float(ordered.mean()),
        brier=float(ordered[:, -1].mean()),
        nll=float(-p[torch.arange(len(target)), target].clamp(min=1e-12).log().mean()),
        totalVariation=float(0.5 * (p - orig).abs().sum(1).mean()),
        change=float(diff.mean()),
        handsWorse=int((by_hand > 1e-7).sum()),
        handsBetter=int((by_hand < -1e-7).sum()),
        maxChange=float((p - orig).abs().max()),
    )


@torch.inference_mode()
def sensitivity(bank, source):
    torch.set_num_threads(2)
    require(sha(bank) == read(HERE / "matrices.json")["input"], "Banco distinto")
    with (
        np.load(bank, allow_pickle=False) as f,
        np.load(source, allow_pickle=False) as r,
    ):
        x, y = [torch.from_numpy(f["verifica_" + k]) for k in ["x", "label"]]
        hands = r["seed"]
        np.testing.assert_array_equal(r["x"], x.numpy())
        np.testing.assert_array_equal(r["y"], y.numpy())
    cards = read(HERE / "Entrenamiento.json")
    out = dict(n=len(x), hands=len(np.unique(hands)), families=[])
    variants = ["original", "detalle", "referencias", "secuencia", "corona"]
    prepared = {k: variant(x, k) for k in variants}
    for family in range(4):
        nets = [
            network(i, cards[i], HERE / "pesos" / f"{i}.npz")
            for i in [2 * family, 2 * family + 1]
        ]
        result = dict(dense=bool(family % 2), active=family >= 2)
        for name in variants:
            p = torch.stack(
                [
                    torch.cat(
                        [net(block).softmax(1) for block in prepared[name].split(160)]
                    )
                    for net in nets
                ]
            ).mean(0)
            if name == "original":
                orig = p
            result[name] = score(p, orig, y, hands)
        require(result["corona"]["maxChange"] < 1e-4, "Rotación de la corona")
        if not family % 2:
            require(
                result["detalle"]["maxChange"] == 0,
                "El bloque de detalle alteró el brazo base",
            )
        out["families"].append(result)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bank", type=Path)
    parser.add_argument("verification", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(sensitivity(args.bank, args.verification), indent=2, allow_nan=False)
    )
