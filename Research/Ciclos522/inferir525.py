"""Trayectoria de cuatro lecturas en una misma toma, sin datos de otras manos."""

from functools import lru_cache
from hashlib import sha256
import json
import numpy as np
import torch
from train525 import Model
from datos512 import feature
from rutas526 import HERE

FIELDS = "event arrived late point before deficit".split()
ENDS = (8.25, 8.75, 9.25, 9.75)


@lru_cache(None)
def load(i):
    f = HERE / f"nube/pesos/color{i}.npz"
    card = json.loads(f.with_suffix(".json").read_text())
    if (
        card["index"] != i
        or (card["arm"], card["fold"]) != divmod(i, 4)
        or sha256(f.read_bytes()).hexdigest() != card["sha256"]
    ):
        raise ValueError("Pesos inválidos")
    m = Model(i // 4)
    with np.load(f, allow_pickle=False) as z:
        m.load_state_dict({k: torch.from_numpy(z[k]) for k in z})
    return m.eval()


@torch.inference_mode()
def predict(x):
    if len(x) == 0:
        raise ValueError("Lote vacío")
    z = torch.from_numpy(feature(x))
    preds = []
    focus = []
    quality = []
    for i in range(16):
        m = load(i)
        parts = []
        early = m.bins < 8
        for a in z.split(128):
            v, t, _, w, logits, _ = m(a, True)
            if (i // 4) % 2:
                quality.append(logits.softmax(-1)[:, 12:16, :, 0].mean(1).numpy())
                focus.append(w[:, 12:16].mean(1).numpy())
            ev, arr, late = v[:, :, :3].sigmoid().unbind(-1)
            parts.append(
                torch.stack(
                    [
                        ev,
                        arr,
                        late,
                        t.softmax(-1) @ m.bins,
                        t[:, :, early].softmax(-1) @ m.bins[early],
                        0.1 + 0.05 * v[:, :, 3],
                    ],
                    -1,
                )
            )
        preds.append(torch.cat(parts).numpy())
    data = np.stack(preds, 1).astype(float)
    if not np.isfinite(data).all():
        raise ValueError("Salida no finita")
    out = []
    weights = np.concatenate(focus).reshape(8, len(data), 25).mean(0)
    trust = np.concatenate(quality).reshape(8, len(data), 25).mean(0)
    for mat, wt, p in zip(data, weights, trust, strict=True):
        seq = mat.mean(0)
        q = dict(zip(FIELDS, seq[-1].tolist()))
        q.update({k + "SD": float(v) for k, v in zip(FIELDS, mat[:, -1].std(0))})
        q["curve"] = dict(zip(FIELDS, seq.T.tolist()))
        q["arms"] = mat.reshape(4, 4, 4, len(FIELDS)).mean(1)[:, -1].tolist()
        q["sustain"] = float(np.median(seq[1:, 1]))
        q["support"] = float(np.median(seq[:, 2]))
        q["spread"] = float(np.ptp(seq[1:, 3]))
        q["advance"] = float(seq[-1, 1] - seq[0, 1])
        q["weights"] = wt.tolist()
        q["trust"] = p.tolist()
        out.append(q)
    return out
