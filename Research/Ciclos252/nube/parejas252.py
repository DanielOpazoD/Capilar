"""Localizar la separación de los pares igualando una parte del perfil en cada ensayo."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from estres import HERE, forecast, read, require, sha, individuos
from referencia250 import network as historical, PREVIOUS


def contrasts(pair):
    # Pareja x 2 x 38 x 92. La media es simétrica en los dos elementos.
    avg = pair.mean(1, keepdim=True)
    all_fields = slice(None)
    center = list(range(14, 34)) + list(range(66, 76))
    rim = list(range(34, 66)) + list(range(76, 92))
    fields = [
        ("original", slice(0, 0), all_fields),
        ("early", slice(0, 22), all_fields),
        ("late", slice(22, None), all_fields),
        ("tail", slice(30, None), all_fields),
        ("reference", all_fields, slice(0, 14)),
        ("center", all_fields, center),
        ("rim", all_fields, rim),
        ("all", all_fields, all_fields),
    ]
    for name, span, channels in fields:
        q = pair.clone()
        q[:, :, span, channels] = avg[:, :, span, channels]
        yield name, q


def predictions(w):
    x = w.flatten(0, 1)
    z = individuos(x)[:, :, :39].reshape(len(x), 4, 2, 39).mean(2)
    baseline = []
    for i in (2, 3):
        f = torch.cat([historical(i)(d).softmax(1) for d in x.split(80)], 0)
        baseline.append(f.numpy().astype(float))
    return np.concatenate([np.mean(baseline, 0)[:, None, :], z], axis=1)


def score(scores, mask):
    p, _ = forecast(scores)
    p = p.reshape(-1, 2)[mask]
    gap = p[:, 0] - p[:, 1]
    return dict(
        gapMean=float(gap.mean()),
        gapMedian=float(np.median(gap)),
        ordered=int((gap > 1e-6).sum()),
        ties=int((abs(gap) <= 1e-6).sum()),
        gapMax=float(abs(gap).max()),
    )


@torch.inference_mode()
def evaluate(bank):
    torch.set_num_threads(1)
    record = read(HERE / "Referencia.json")
    require(record["input"] == sha(bank), "Banco")
    cards = read(HERE / "Entrenamiento.json")
    require(
        [sha(HERE / f"pesos/{i}.npz") for i in range(8)]
        == [c["sha256"] for c in cards],
        "Pesos",
    )
    require(
        [sha(PREVIOUS / f"nube/pesos/{i}.npz") for i in (2, 3)] == record["weights"],
        "Pesos históricos",
    )
    with np.load(bank, allow_pickle=False) as f:
        x, y = f["verifica_x"], f["verifica_label"]
    # Formar los 480 pares sin filtrar por tiempo ni por déficit de la cola.
    pos = np.flatnonzero(y[:, 2] >= 0)
    neg = y[pos, 2].astype(int)
    require(len(pos) == len(np.unique(neg)) == 480, "Parejas")
    pairs = torch.from_numpy(x[np.stack([pos, neg], 1)])
    results = {}
    for tag, w in contrasts(pairs):
        out = predictions(w)
        # Solo el evaluador identifica los pares con detención al 89–<90 %.
        mask = (
            (y[neg, 4] > 0)
            & (y[neg, 5] > 0)
            & (y[neg, -1] > 0.10)
            & (y[neg, -1] <= 0.11)
        )
        require(mask.sum() == 178, "Frontera")
        diff = (w[:, 0] - w[:, 1]).abs().amax((1, 2))
        results[tag] = dict(
            identical=int((diff[mask] == 0).sum()),
            scores=[score(out[:, j], mask) for j in range(5)],
        )
    require(
        all(z["gapMax"] < 1e-6 for z in results["all"]["scores"]), "Separación espuria"
    )
    return dict(
        input=record["input"],
        source=sha(Path(__file__)),
        weights=[c["sha256"] for c in cards],
        historical=record["weights"],
        pairs=480,
        edge=178,
        tests=results,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--banco", type=Path, required=True)
    print(json.dumps(evaluate(p.parse_args().banco), indent=2, allow_nan=False))
