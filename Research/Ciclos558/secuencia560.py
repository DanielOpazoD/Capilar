"""Lectura por archivo. La evaluación de 556 y 562 comparte imágenes y duración disponible."""

from hashlib import sha256

import numpy as np

from camara558 import GROUPS, WORK, T, store, times
from optica559 import load
from paneles558 import BLOCKS, HERE

CUTS = (6, 7, 8)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def setdata(group, previous=False):
    from nivel552 import observations

    seq = {**GROUPS, **BLOCKS}[group]
    z, ab, m = zip(*(load(s) for s in seq))
    dt = np.concatenate(
        [
            [times(s)[0] - a["onset"] for a in meta]
            for s, meta in zip(seq, m, strict=True)
        ]
    )
    data = dict(
        hands=np.repeat(seq, 9),
        z=np.concatenate(z),
        ab=np.concatenate(ab),
        m=sum(m, []),
        dt=dt,
    )
    if previous:
        block = []
        for s, anchor in zip(seq, ab, strict=True):
            with np.load(store(s), allow_pickle=False) as f:
                block.append(observations(f["x"], f["raw"], anchor))
        data["old"] = np.concatenate(block)
    return data


def limits(d, cut):
    # Final físico del archivo respecto de la retirada que encontró el lector.
    return np.minimum(8.0, cut + d["dt"])


def clip(z, ends):
    return np.where(T[None, :, None] <= ends[:, None, None] + 1e-5, z, 0)


def legacy(z, ends, ab, m):
    from decision556 import decide
    from dinamica554 import indicators
    from inferir556 import predict
    from nivel552 import truncate

    u = truncate(z, ends)
    e = indicators(u, ab, m, predict(u))
    a = decide(e, np.full((len(m), 16), np.nan), "8")
    return dict(
        original=a["pred"],
        raw556=a["raw"],
        eligible556=a["eligible"],
        score556=a["score"],
        support556=e["ok"],
        event556=e["event"],
        spread556=e["spread"],
        hit556=e["hit"],
        progress556=e["progress"],
        slope556=e["slope"],
        stable556=e["steady"],
        err556=e["error_rate"],
    )


def weights(index):
    import json

    import torch

    from train562 import Model

    path = HERE / f"nube/pesos/color{index}.npz"
    card = json.loads(path.with_suffix(".json").read_text())
    assert card["index"] == index and (card["arm"], card["fold"]) == divmod(index, 4)
    assert (
        digest(path) == card["sha256"] and digest(HERE / "train562.py") == card["model"]
    )
    model = Model()
    with np.load(path, allow_pickle=False) as f:
        model.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
    return model.eval()


def predict(z):
    import torch

    from train562 import features

    torch.set_num_threads(1)
    answers = []
    with torch.inference_mode():
        source = torch.tensor(z, dtype=torch.float32)
        for arm in range(4):
            a = features(source, arm)
            for fold in range(4):
                model = weights(4 * arm + fold)
                p = torch.cat([model(y) for y in a.split(128)])
                p[:, :, [0, 1, 3, 4]] = p[:, :, [0, 1, 3, 4]].sigmoid()
                p[:, :, 2] += 4
                p[:, :, 5] = torch.nn.functional.softplus(p[:, :, 5])
                p[:, :, 6] /= 10
                answers.append(p.numpy())
    result = np.stack(answers, 2)
    assert np.isfinite(result).all()
    return result


if __name__ == "__main__":
    from politica556 import verify

    verify()
    name = "ajuste"
    d = setdata(name, previous=True)
    for k in CUTS:
        old = legacy(d["old"], limits(d, k), d["ab"], d["m"])
        np.savez(WORK / f"ant-{name}-{k}.npz", **old)
        print(name, k, len(d["z"]), flush=True)
