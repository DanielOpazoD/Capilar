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
    if kind == "gradiente":
        z[:, :, 66:] *= -1
    elif kind == "referencias":
        z[:, :, :14] = rev[:, :, :14]
    elif kind == "corona":
        # Se cambia el sector asignado a la trayectoria completa de cada zona externa.
        colors = z[:, :, 34:66].unflatten(2, (8, 4))
        vectors = z[:, :, 76:92].unflatten(2, (8, 2))
        colors[:] = colors.roll(3, 2)
        vectors[:] = vectors.roll(3, 2)
    elif kind == "cola":
        # Un control temporal negativo afecta solo al tramo posterior a 6,5 s.
        z[:, 25:] = z[:, 24:25].clone()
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
    ii = torch.where(y[:, 2] >= 0)[0]
    jj = y[ii, 2].long()
    assert len(ii) > 0 and (y[ii, 0] == 1).all() and (y[jj, 0] == 0).all()
    sep = p[jj, -1] - p[ii, -1]
    return dict(
        paired=len(sep),
        preferred=int((sep > 0).sum()),
        ties=int((sep == 0).sum()),
        medianGap=float(sep.quantile(0.5)),
        controlsOver90=int(((target == 38) & (p[:, -1] < 0.1)).sum()),
        rps=float(ordered.mean()),
        brier=float(ordered[:, -1].mean()),
        nll=float(-p[torch.arange(len(target)), target].clamp(min=1e-12).log().mean()),
        totalVariation=float(0.5 * (p - orig).abs().sum(1).mean()),
        change=float(diff.mean()),
        handsWorse=int((by_hand > 1e-7).sum()),
        handsBetter=int((by_hand < -1e-7).sum()),
        maxChange=float((p - orig).abs().max()),
    )


def forecasts(nets, x, y, hands, pair_prediction):
    """El modelo de detención se contrasta en sus ventanas de entrenamiento tardías."""
    yes = torch.where(y[:, 2] >= 0)[0]
    no = y[yes, 2].long()
    all_results = [m.forecast(x) for m in nets]
    color = all_results[0][0]
    for c, _ in all_results:
        torch.testing.assert_close(c, color)
    cuts = [13, 21, 29, 34]
    gaps = {}
    for n in cuts:
        gap = max(
            float((m.forecast(x[:, :n])[1][:, -1] - p[:, n - 1]).abs().max())
            for m, (_, p) in zip(nets, all_results)
        )
        require(gap < 1e-5, "El pronóstico depende de cuadros futuros")
        gaps[n] = gap
    pred = torch.stack([p for _, p in all_results]).mean(0)
    pair_prediction.append(pred)
    return dict(gaps=gaps, **test_errors(color, pred, yes, no, hands))


def test_errors(color, pred, yes, no, hands):
    def group(index):
        target = color[index, 16:].double()
        hold = (color[index, 12:-4].double() - target).abs().mean((1, 2))
        model = (pred[index, 12:-4].double() - target).abs().mean((1, 2))
        _, positions = np.unique(hands[index.numpy()], return_inverse=True)
        by_hand = np.bincount(positions, weights=(model - hold).numpy()) / np.bincount(
            positions
        )
        return dict(
            n=len(index),
            hands=len(by_hand),
            hold=float(hold.mean()),
            predicted=float(model.mean()),
            improved=int((model < hold).sum()),
            handsImproved=int((by_hand < 0).sum()),
        )

    return dict(controls=group(no), recoveries=group(yes))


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
    variants = ["original", "gradiente", "referencias", "secuencia", "corona", "cola"]
    prepared = {k: variant(x, k) for k in variants}
    predictions = []
    for family in range(4):
        nets = [
            network(i, cards[i], HERE / "pesos" / f"{i}.npz")
            for i in [2 * family, 2 * family + 1]
        ]
        result = dict(family=family)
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
        if family != 3:
            require(
                result["gradiente"]["maxChange"] == 0,
                "El bloque de detalle alteró el brazo base",
            )
        if family >= 2:
            result["forecast"] = forecasts(nets, x, y, hands, predictions)
        out["families"].append(result)
    yes = torch.where(y[:, 2] >= 0)[0]
    out["combined"] = test_errors(
        nets[0].forecast(x)[0],
        torch.stack(predictions).mean(0),
        yes,
        y[yes, 2].long(),
        hands,
    )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bank", type=Path)
    parser.add_argument("verification", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(sensitivity(args.bank, args.verification), indent=2, allow_nan=False)
    )
