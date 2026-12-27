"""Comparador histórico de los mismos perfiles e intervenciones. Solo la selección 143."""

from pathlib import Path
import argparse, json, sys

import numpy as np
import torch
from estres import perturbations, summarize, sha, read, HERE, SEED

PAST = HERE.parents[1] / "Ciclos222"
sys.path.insert(0, str(PAST))
from inferir223 import infer


@torch.inference_mode()
def historical(bank):
    torch.set_num_threads(1)
    p = PAST / "nube"
    frozen = read(p / "Estres.json")
    weights = [sha(p / "pesos" / f"{i}.npz") for i in range(8)]
    assert weights == frozen["weights"] and sha(bank) == frozen["input"]
    assert sha(PAST / "inferir223.py") == frozen["inference"]
    assert frozen["seed"] == SEED
    assert read(p / "Nube.json")["sources"]["model"] == sha(PAST / "train223.py")
    with np.load(bank, allow_pickle=False) as src:
        x, y = [torch.from_numpy(src["verifica_" + k]) for k in ("x", "label")]
    scores = {}
    for name, w in perturbations(x, y):
        z = infer(w)
        if name == "clean":
            clean = z
        assert z.shape == (1915, 4, 156)
        record = [
            summarize(y.numpy(), z[:, j], clean[:, j], j, z[:, 0]) for j in range(4)
        ]
        if name in frozen["tests"]:
            for a, b in zip(record, frozen["tests"][name], strict=True):
                for key in ["mae", "brier", "hits", "over90", "events90"]:
                    assert abs(a[key] - b[key]) < 1e-6
        scores[name] = [
            dict(
                hits=v["hits"],
                over90=v["over90"],
                events90=v["events90"],
                mae=v["mae"],
                brier=v["brier"],
                drift=v["displacement"],
                slow=v["duration"][2]["hit"],
                maximum=float(abs(z[:, j, :42] - clean[:, j, :42]).max()),
            )
            for j, v in enumerate(record)
        ]
        print(name, scores[name][3], file=sys.stderr, flush=True)
    return dict(
        seed=SEED,
        input=sha(bank),
        inference=frozen["inference"],
        weights=weights,
        benchmark=sha(HERE / "estres.py"),
        script=sha(Path(__file__)),
        results=scores,
    )


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--banco", required=True, type=Path)
    print(json.dumps(historical(args.parse_args().banco), indent=1, allow_nan=False))
