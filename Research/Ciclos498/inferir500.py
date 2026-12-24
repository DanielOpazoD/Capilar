"""Ensamble temporal. Inferencia a partir de una sola toma o de un lote."""

from functools import lru_cache
from hashlib import sha256
import json
import numpy as np
import torch
from rutas502 import HERE, WORK
from train500 import Model, initial


@lru_cache(None)
def load(index):
    path = HERE / f"nube/pesos/color{index}.npz"
    card = json.loads(path.with_suffix(".json").read_text())
    assert (
        card["index"] == index
        and card["sha256"] == sha256(path.read_bytes()).hexdigest()
    )
    model = Model(index // 4)
    with np.load(path, allow_pickle=False) as f:
        model.load_state_dict({k: torch.from_numpy(f[k]) for k in f})
    return model.eval()


FIELDS = "event late errorEvent errorLate point before deficit8 end tail".split()


@torch.inference_mode()
def predict(x, folds=None):
    if x.ndim != 3 or x.shape[1:] != (19, 420) or not np.isfinite(x).all():
        raise ValueError("Señales incompatibles")
    if folds is not None:
        assert len(folds) == len(x) and set(folds) <= set(range(4))
    groups = []
    for i in range(16):
        m = load(i)
        parts = []
        for a in torch.as_tensor(x, dtype=torch.float32).split(64):
            v, t, d = m(a)
            ev, lt, ee, el = v.sigmoid().unbind(1)
            e0, l0 = initial(a)
            p = t.softmax(1)
            pre = m.bins < 8
            q = t[:, pre].softmax(1)
            parts.append(
                torch.stack(
                    [
                        ev,
                        lt,
                        torch.where(e0 >= 0.5, 1 - ee, ee),
                        torch.where(l0 >= 0.5, 1 - el, el),
                        p @ m.bins,
                        q @ m.bins[pre],
                        0.10 + 0.05 * d[:, 15],
                        0.10 + 0.05 * d[:, -1],
                        p[:, ~pre].sum(1),
                    ],
                    1,
                )
            )
        groups.append(torch.cat(parts).numpy())
    arr = np.stack(groups, 1).astype(float)
    if folds is not None:
        arr = arr[
            np.arange(len(x))[:, None], np.asarray(folds)[:, None] + 4 * np.arange(4)
        ]
    rows = []
    for a in arr:
        avg = dict(zip(FIELDS, a.mean(0).tolist()))
        avg.update({k + "SD": float(v) for k, v in zip(FIELDS, a.std(0))})
        avg["arms"] = a.reshape(4, -1, len(FIELDS)).mean(1)[:, :2].tolist()
        rows.append(avg)
    return rows


def history():
    from politica496 import decide
    from evidencia495 import write
    from residual498 import predict as optical

    path = WORK.parent / "ciclos492"
    old = json.loads((path / "historico.json").read_text())
    for tag in ("desarrollo", "examen", "replica", "extra"):
        old.extend(json.loads((path / f"evidencia{tag}.json").read_text())["rows"])
    card = json.loads((HERE / "nube/matrices.json").read_text())
    out = []
    with np.load(WORK / "nube/banco500.npz", allow_pickle=False) as f:
        for key, seeds in card["seeds"].items():
            x = f[key + "_x"]
            y = f[key + "_label"]
            for k in ["x", "label"]:
                assert (
                    sha256(f[key + "_" + k].tobytes()).hexdigest()
                    == card["hashes"][key + "_" + k]
                )
            rows = [r for s in seeds for r in old if r["seed"] == s]
            folds = y[:, 3].astype(int) if key == "entrena" else None
            for r, n, t in zip(rows, predict(x, folds), y[:, 0], strict=True):
                assert abs((r["T"] or 0) - t) < 1e-5
                r = decide(r)
                r.update(neural=n, residual=optical(r), subset=key)
                out.append(r)
    assert len(out) == 2016
    write(WORK / "historico.json", out)


if __name__ == "__main__":
    torch.set_num_threads(1)
    history()
