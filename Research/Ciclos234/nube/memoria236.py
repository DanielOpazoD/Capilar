"""¿Arrastra la primera mitad de la toma el peso de los testigos al cambiar la fuga?"""

import argparse
import json
from pathlib import Path
import numpy as np
import torch

from estres import (
    HERE,
    network,
    forecast,
    perturbations,
    read,
    reference_stats,
    require,
    sha,
    switch_sensitivity,
)


def context(half):
    def replace(_module, args):
        z = args[0]
        current, local, _ = z.chunk(3, -1)
        if half:
            chunks = current.chunk(2, dim=1)
            new = torch.cat(
                [c.mean(1, keepdim=True).expand_as(c) for c in chunks], dim=1
            )
        else:
            new = local
        # La entrada por ventana y la media de cinco ventanas quedan intactas.
        return (torch.cat([current, local, new], -1),)

    return replace


def trial(challenges, mode):
    handles = []
    try:
        if mode != "full":
            for i in (2, 3, 6, 7):
                handles.append(
                    network(i).reference.combine.register_forward_pre_hook(
                        context(mode == "half")
                    )
                )
        measured = {tag: reference_stats(x) for tag, x in challenges.items()}
        report = switch_sensitivity(measured)
        return {
            k: {m: [float(np.mean(v)) for v in a] for m, a in report[k].items()}
            for k in ("stable", "early", "late")
        }
    finally:
        for h in handles:
            h.remove()


def forecast_test(x, y, j, stress):
    def predict():
        scores = [
            torch.cat([network(i)(d).softmax(1) for d in x.split(80)])
            .numpy()
            .astype(float)
            for i in (j * 2, j * 2 + 1)
        ]
        p, t = forecast(np.mean(scores, axis=0))
        return (
            (y[:, 0] > 0) & (abs(t - y[:, 1]) < 0.5),
            (y[:, 0] == 0) & (p > 0.90),
            abs(t - y[:, 1])[y[:, 0] > 0].mean(),
        )

    old, high, mae = predict()
    require(
        old.sum() == stress["hits"] and high.sum() == stress["over90"],
        "Resultados históricos",
    )
    np.testing.assert_allclose(mae, stress["mae"], atol=1e-6)
    handles = []
    try:
        for i in (j * 2, j * 2 + 1):
            handles.append(
                network(i).reference.combine.register_forward_pre_hook(context(False))
            )
        new, risk, err = predict()
    finally:
        for h in handles:
            h.remove()
    return dict(
        family=j,
        hits=int(new.sum()),
        lost=int((old & ~new).sum()),
        gained=int((new & ~old).sum()),
        over90=int(risk.sum()),
        added=int((risk & ~high).sum()),
        removed=int((high & ~risk).sum()),
        mae=float(err),
    )


@torch.inference_mode()
def evaluate(bank):
    torch.set_num_threads(1)
    stress = read(HERE / "Estres.json")
    require(sha(bank) == stress["input"], "Banco")
    require(
        [sha(HERE / "pesos" / f"{i}.npz") for i in range(8)] == stress["weights"],
        "Pesos",
    )
    with np.load(bank, allow_pickle=False) as f:
        x, y = [torch.from_numpy(f["verifica_" + key]) for key in ("x", "label")]
    challenges = {
        k: z
        for k, z in perturbations(x, y)
        if k in {"halo", "shaft", "switch", "reverse"}
    }
    leak = (challenges["halo"] - x)[:, :, :3].norm(dim=-1)
    modes = {k: trial(challenges, k) for k in ("full", "half", "local")}
    for k, d in modes["full"].items():
        for m, v in d.items():
            np.testing.assert_allclose(
                v, np.mean(stress["references"][k][m], axis=1), atol=1e-6
            )
    return dict(
        script=sha(Path(__file__)),
        stress=sha(HERE / "Estres.json"),
        families=[1, 3],
        injectedAmplitude=[float(t.mean()) for t in leak.chunk(2, dim=1)],
        interventions=modes,
        localVsFull={
            k: [forecast_test(w, y.numpy(), j, stress["tests"][k][j]) for j in (1, 3)]
            for k, w in {"clean": x, **challenges}.items()
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--banco", type=Path, required=True)
    print(json.dumps(evaluate(parser.parse_args().banco), indent=2, allow_nan=False))
