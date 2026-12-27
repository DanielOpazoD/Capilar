"""Respuesta ante impulsos artificiales de color en selección 143, antes de los filtros."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train213 import stabilize

from comprobar import HERE, network, read, require, sha

SEED = 213613
AMPLITUDE = 0.12


def cases(x):
    # Una ventana interior y signo al azar por perfil, idénticos en las ocho redes.
    gen = torch.Generator().manual_seed(SEED)
    t = torch.randint(1, x.size(1) - 1, (len(x),), generator=gen)
    d = (torch.randint(0, 2, (len(x),), generator=gen) * 2 - 1) * AMPLITUDE
    i = torch.arange(len(x))
    clean = stabilize(x)[0][..., 1]
    tests = []
    for zones in (1, 13):
        sample = x.clone()
        # Canal verde en 4 log[(lineal + 0,012)/(reposo + 0,012)].
        sample[i, t, 15 : 15 + 4 * zones : 4] += d[:, None]
        require(bool((sample.abs() <= 8).all()), "Fuera del intervalo de entrada")
        require(int((sample != x).sum()) == len(x) * zones, "N.º de impulsos")
        diff = stabilize(sample)[0][..., 1] - clean
        impact = (diff[i, t, 0] / d).abs()
        if zones == 13:
            # Una alteración común a todas las zonas conserva su amplitud.
            torch.testing.assert_close(
                diff[i, t, :], d[:, None].expand(-1, 13), atol=2e-6, rtol=1e-4
            )
        tests.append(
            (
                sample,
                {
                    "zones": zones,
                    "centerRelative": float(impact.mean()),
                    "centerRelativeP95": float(impact.quantile(0.95)),
                    "adjacentRelative": float(
                        (
                            (diff[i, t - 1, 0].abs() + diff[i, t + 1, 0].abs())
                            / d.abs()
                        ).mean()
                    ),
                    "offCenterRelative": float(
                        (diff[i, t, 1:].abs() / d.abs()[:, None]).mean()
                    ),
                },
            )
        )
    return tests


def infer(m, x):
    out = [m(v, aux=True) for v in x.split(160)]
    p = torch.cat([o[0] for o in out]).softmax(-1)[:, :38].sum(1)
    mean = torch.cat([o[2] for o in out])
    return p, mean


def compare(ref, perturbed, y):
    positive = y[:, 0] > 0
    p0, t0 = ref
    p, t = perturbed
    valid0 = (t0[positive] - y[positive, 1]).abs() < 0.5
    valid = (t[positive] - y[positive, 1]).abs() < 0.5
    diff = (t[positive] - t0[positive]).abs()
    return {
        "crossDiff": float((p - p0).abs().mean()),
        "crossDiffP95": float((p - p0).abs().quantile(0.95)),
        "timeDiff": float(diff.mean()),
        "timeDiffP95": float(diff.quantile(0.95)),
        "timeShiftOverHalf": int((diff >= 0.5).sum()),
        "gained": int((valid & ~valid0).sum()),
        "lost": int((~valid & valid0).sum()),
        "addedHighControls": int((~positive & (p0 <= 0.90) & (p > 0.90)).sum()),
        "removedHighControls": int((~positive & (p0 > 0.90) & (p <= 0.90)).sum()),
    }


@torch.inference_mode()
def run(bank):
    torch.set_num_threads(1)
    signature = sha(bank)
    require(signature == read(HERE / "matrices.json")["input"], "Banco")
    with np.load(bank, allow_pickle=False) as data:
        x, y = [torch.from_numpy(data["verifica_" + k]) for k in ("x", "label")]
    tests = cases(x)
    rows = []
    cards = read(HERE / "Entrenamiento.json")
    for i in range(8):
        m = network(i, cards[i], HERE / "pesos" / f"{i}.npz")
        ref = infer(m, x)
        rows.append(
            {
                "index": i,
                "sha256": cards[i]["sha256"],
                "tests": [
                    {"zones": stats["zones"], **compare(ref, infer(m, w), y)}
                    for w, stats in tests
                ],
            }
        )
    return {
        "input": signature,
        "seed": SEED,
        "amplitude": AMPLITUDE,
        "profiles": len(x),
        "crossings": int(y[:, 0].sum()),
        "stabilize": [s for _, s in tests],
        "results": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--banco", required=True, type=Path)
    print(json.dumps(run(parser.parse_args().banco), indent=2, allow_nan=False))
