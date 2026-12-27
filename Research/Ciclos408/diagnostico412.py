"""Variación de tiempo al cambiar la cinética sobre la misma escena."""

import json

import numpy as np

from datos408 import HERE, W


def summarize(t, pred, ids, seed):
    assert ids.shape == (96, 3)
    assert np.all(t[ids] == np.asarray([6.5, 7.5, 8.5]))
    assert np.all(np.ptp(seed[ids], axis=1) == 0)
    a = np.array(pred)[ids]
    delta = a[:, 2] - a[:, 0]
    return {
        "means": a.mean(0).tolist(),
        "ordered": int(np.all(np.diff(a, axis=1) > 0, axis=1).sum()),
        "n": len(a),
        "delta": float(delta.mean()),
        "maeDelta": float(abs(delta - 2).mean()),
        "mae": float(abs(a - t[ids]).mean()),
        "positive": int((delta > 0).sum()),
        "hands": [float(delta[seed[ids[:, 0]] == i].mean()) for i in np.unique(seed)],
        "predictions": a.tolist(),
    }


def run():
    import torch
    from inferir402 import predict as previous

    from inferir408 import NAMES, predict
    from lector412 import verify

    verify()
    torch.set_num_threads(1)
    d = dict(np.load(W / "velocidad/velocidad412.npz", allow_pickle=False))
    assert set(d["seed"]) == set(range(30804001, 30804013)) and len(d["X"]) == 288
    ids = d["trios"]
    assert len(np.unique(ids)) == 288
    for k in ("double", "motion", "crf"):
        assert np.all(np.ptp(d[k][ids].astype(int), axis=1) == 0)
    old = previous(d["X"])
    new = predict(d["X"])
    rows = {k: [r[k]["median"] for r in new] for k in NAMES}
    rows["406"] = [r["conjunto"]["median"] for r in old]
    result = {k: summarize(d["T"], v, ids, d["seed"]) for k, v in rows.items()}
    (HERE / "Velocidad412.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )
    for k, r in result.items():
        print(k, r["ordered"], *[round(r[j], 3) for j in ["delta", "maeDelta", "mae"]])


if __name__ == "__main__":
    run()
