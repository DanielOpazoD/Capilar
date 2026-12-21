"""Análisis posterior de la relación entre las dos salidas de suficiencia, sin cambiar el lector."""

import argparse, json
from pathlib import Path
import numpy as np
import torch
from comprobar import HERE, network, read, require, sha


def diagnostic(t, mean, y):
    gap = t[:, 0] - t[:, 1]
    expected = (y[:, 0:1] == 1) & (
        np.abs(mean[:, None] - y[:, 1:2]) < np.array([0.5, 1.0])
    )
    projection = t.copy()
    ix = gap > 0
    projection[ix] = t[ix].mean(1, keepdims=True)
    assert np.all(projection[:, 0] <= projection[:, 1])
    before = np.mean((t - expected) ** 2, axis=1)
    after = np.mean((projection - expected) ** 2, axis=1)
    assert np.max(after - before) < 1e-10
    return dict(
        inversions=int(ix.sum()),
        above1pp=int((gap > 0.01).sum()),
        above5pp=int((gap > 0.05).sum()),
        maxGap=float(gap.max()),
        brierBefore=float(before.mean()),
        brierProjected=float(after.mean()),
    )


@torch.inference_mode()
def run(path):
    torch.set_num_threads(1)
    require(sha(path) == read(HERE / "matrices.json")["input"], "Banco distinto")
    with np.load(path, allow_pickle=False) as f:
        x = torch.from_numpy(f["verifica_x"])
        y = f["verifica_label"]
    cards = read(HERE / "Entrenamiento.json")
    probes = read(HERE / "Sondas.json")["individual"]
    out = []
    all_t = []
    all_p = []
    for i in range(8):
        m = network(i, cards[i], HERE / "pesos" / f"{i}.npz")
        blocks = [m(piece, aux=True) for piece in x.split(160)]
        logits, t, mean, _ = [torch.cat(entries) for entries in zip(*blocks)]
        t = t.sigmoid().double().numpy()
        all_t.append(t)
        all_p.append(logits.softmax(1).double().numpy())
        result = diagnostic(t, mean.numpy(), y)
        assert result["inversions"] == probes[i]["trust"]["nonmonotone"]
        out.append(result)
    p = np.mean(all_p, axis=0)[:, :38]
    date = (p @ (np.arange(38) * 0.25 + 0.375)) / p.sum(1)
    return dict(individual=out, aggregate=diagnostic(np.mean(all_t, axis=0), date, y))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bank", type=Path)
    print(json.dumps(run(parser.parse_args().bank), indent=2, allow_nan=False))
