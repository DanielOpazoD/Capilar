import json
from hashlib import sha256
import numpy as np
from grupos544 import WORK, root, GROUPS, TRAIN
from rutas544 import HERE
from color542 import learn, challenge, reconstruct


def read_groups(groups):
    x = []
    meta = []
    audit = []
    for name in groups:
        for s in GROUPS[name]:
            with np.load(WORK / f"data/{s}.npz") as f:
                x.append(f["x"])
                meta.extend(json.loads(str(f["meta"])))
                audit.append(f["audit"])
    return np.concatenate(x), meta, np.concatenate(audit)


def labels(xs, meta, audit, groups):
    y = []
    for group in groups:
        for seed in GROUPS[group]:
            for r in json.loads((root(seed) / f"meta/{seed}.json").read_text()):
                j = len(y)
                m = meta[j]
                a = audit[j]
                assert r["key"] == m["key"]
                u = xs[j, :, 140] + m["onset"] - m["pre"]
                truth = np.interp(u, np.arange(301) / 30, r["recovery"] or [0.0] * 301)
                good = (a[:, 0] > 0) & (a[:, 1] >= 0.8) & (a[:, 3] <= 1)
                y.append(
                    np.r_[
                        float(r["case"] != "nula"),
                        r["T"] or 0.0,
                        truth,
                        good.astype(float),
                    ]
                )
    return np.asarray(y, "f")


def prepare():
    data = {}
    seeds = {}
    for name, groups in [("entrena", TRAIN), ("verifica", ["val"])]:
        x, m, g = read_groups(groups)
        if name == "entrena":
            w = learn(x)
            np.save(HERE / "Rojo542.npy", w)
        else:
            (HERE / "Exposicion542.json").write_text(
                json.dumps(challenge(x, w), indent=2) + "\n"
            )
        seeds[name] = [s for k in groups for s in GROUPS[k]]
        data[name + "_x"] = np.concatenate([x, reconstruct(x, w)], 2)
        data[name + "_label"] = labels(x, m, g, groups)
    path = WORK / "nube/banco543.npz"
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
