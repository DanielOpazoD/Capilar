"""Por mano y por fotograma. Las etiquetas nunca entran en el tensor óptico."""

from hashlib import sha256
import json
import numpy as np
from rutas538 import WORK, HERE
from extraer536 import GROUPS, root


def read_groups(groups):
    xs = []
    rows = []
    for name in groups:
        for s in GROUPS[name]:
            with np.load(WORK / f"features/{s}.npz") as z:
                xs.append(z["x"])
                rows.extend(json.loads(str(z["meta"])))
    return np.concatenate(xs), rows


def prepare():
    data = {}
    seeds = {}
    for name, groups in [("entrena", ["A", "B"]), ("verifica", ["val"])]:
        x, meta = read_groups(groups)
        seeds[name] = [s for g in groups for s in GROUPS[g]]
        labels = []
        for seed in seeds[name]:
            for raw in json.loads((root(seed) / f"meta/{seed}.json").read_text()):
                j = len(labels)
                r = meta[j]
                assert r["key"] == raw["key"]
                u = x[j, :, 140] + r["onset"] - r["pre"]
                truth = np.interp(
                    u, np.arange(301) / 30, raw["recovery"] or [0.0] * 301
                )
                labels.append(np.r_[float(r["case"] != "nula"), r["T"] or 0.0, truth])
        data[name + "_x"] = x
        data[name + "_label"] = np.array(labels, "f")
    path = WORK / "nube/banco537.npz"
    np.savez_compressed(path, **data)
    card = dict(
        seeds=seeds,
        n=len(data["entrena_x"]),
        v=len(data["verifica_x"]),
        input=sha256(path.read_bytes()).hexdigest(),
        hashes={k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")


if __name__ == "__main__":
    prepare()
