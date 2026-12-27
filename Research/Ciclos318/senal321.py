"""Reloj y prueba de ambigüedad. Inferencia sobre una sola película."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from reloj317 import resample

from centro318 import observe
from train318 import Net

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build/ciclos318"
KEEP = (
    "244",
    "310",
    "316",
    "via",
    "prior",
    "track",
    "minP",
    "spanT",
    "confidence",
    "shaft",
    "bound",
    "originalT",
    "newT",
    "support",
    "stable",
    "clear",
    "jitter",
    "clock",
)


@lru_cache(maxsize=8)
def network(i):
    m = Net(i // 2)
    with np.load(ROOT / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
    return m.eval()


@torch.inference_mode()
def predict(x):
    if not len(x) or x.shape[1:] != (38, 92) or not np.isfinite(x).all():
        raise ValueError("Perfil inválido")
    torch.set_num_threads(1)
    batches = []
    for j in range(0, len(x), 64):
        block = torch.as_tensor(
            np.ascontiguousarray(x[j : j + 64]), dtype=torch.float32
        )
        out = []
        for i in range(8):
            p, t, r, l, h, _, _, c = network(i)(block)
            out.append(
                torch.stack(
                    [p.sigmoid(), t, r[:, -4:].amax(1), t - l, t + h, c.sigmoid()],
                    dim=1,
                )
            )
        batches.append(torch.stack(out, dim=1).numpy().astype(float))
    z = np.concatenate(batches)
    if not np.isfinite(z).all():
        raise ValueError("Red no finita")
    return z


def summarize(x):
    pred = predict(np.concatenate([x, resample(x, -0.5), resample(x, 0.5)])).reshape(
        3, len(x), 8, 6
    )
    p, t, r, lo, hi, c = np.moveaxis(pred[0], -1, 0)
    q = t[:, 2:]
    clock = np.median(q, axis=1)
    # El desplazamiento esperado depende de dónde se sitúe el cruce dentro del tramo modificado.
    scale = np.interp(clock, [0.5, 7, 9.75], [0, 1, 0]).clip(0.25)
    response = (
        np.median(pred[2, :, 2:, 1], axis=1) - np.median(pred[1, :, 2:, 1], axis=1)
    ) / scale
    result = {
        "date": clock,
        "sd": q.std(1),
        "prob": p[:, 2:].mean(1),
        "floor": p[:, 2:].min(1),
        "score": c[:, 2:].mean(1),
        "guard": c[:, 6:].mean(1),
        "risk": np.quantile(r[:, 2:], 0.8, axis=1),
        "upper": np.median(hi[:, 2:], axis=1),
        "lower": np.median(lo[:, 2:], axis=1),
        "response": response,
        "variation": np.ptp(pred[:, :, 2:, 0].mean(2), axis=0),
    }
    for j in range(4):
        for k, v in [("t", t), ("p", p), ("c", c)]:
            result[k + str(j)] = v[:, 2 * j : 2 * j + 2].mean(1)
    return [{k: float(v[i]) for k, v in result.items()} for i in range(len(x))]


def candidates(old):
    # El permiso para proponer nuevas cifras proviene exclusivamente de los lectores congelados.
    return [i for i, v in enumerate(old) if not v["244"] and (v["310"] or v["316"])]


def evidence(x, old, paths):
    if len(old) != len(x) or len(paths) != len(x):
        raise ValueError("Longitud incompatible")
    if any(set(v) - set(KEEP) for v in old):
        raise ValueError("Se recibieron datos ajenos a la inferencia")
    additional = candidates(old)
    eligible = additional + [
        i for i, v in enumerate(old) if v["244"] and 5.5 <= v["244"]["t90"] < 8
    ]
    obs = [{} for _ in old]
    if eligible:
        for i, r in zip(eligible, summarize(x[eligible]), strict=True):
            obs[i] = r
    for i in additional:
        if not paths[i] or not paths[i].is_file():
            raise FileNotFoundError(paths[i])
        z = observe(paths[i])
        obs[i].update(
            {
                k: z[k]
                for k in (
                    "status",
                    "advantage",
                    "displacement",
                    "radius",
                    "expectedOld",
                    "expectedPrint",
                    "drift",
                    "spread",
                )
            }
        )
    return obs
